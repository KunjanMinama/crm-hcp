import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  updateFormField,
  resetForm,
  logInteraction,
  fetchHCPs,
  fetchMaterials,
} from '../features/interactions/interactionSlice';

const INTERACTION_TYPES = [
  { id: 1, name: 'Meeting' },
  { id: 2, name: 'Phone Call' },
  { id: 3, name: 'Email' },
  { id: 4, name: 'Conference' },
  { id: 5, name: 'Virtual Meeting' },
  { id: 6, name: 'Drop-In' },
];

export default function LogInteractionForm() {
  const dispatch = useDispatch();
  const { form, hcps, materials, loading, success, error } = useSelector(
    (state) => state.interactions
  );
  const [attendeeInput, setAttendeeInput] = useState('');
  const [materialSearch, setMaterialSearch] = useState('');

  useEffect(() => {
    dispatch(fetchHCPs());
    dispatch(fetchMaterials());
  }, [dispatch]);

  const handleChange = (field, value) => {
    dispatch(updateFormField({ field, value }));
  };

  const handleAddAttendee = () => {
    if (attendeeInput.trim()) {
      handleChange('attendees', [...form.attendees, attendeeInput.trim()]);
      setAttendeeInput('');
    }
  };

  const handleRemoveAttendee = (index) => {
    const updated = form.attendees.filter((_, i) => i !== index);
    handleChange('attendees', updated);
  };

  const handleAddMaterial = (material) => {
    const exists = form.materials.find((m) => m.material_id === material.id);
    if (!exists) {
      handleChange('materials', [
        ...form.materials,
        { material_id: material.id, quantity: 1, name: material.name },
      ]);
    }
    setMaterialSearch('');
  };

  const handleRemoveMaterial = (materialId) => {
    handleChange(
      'materials',
      form.materials.filter((m) => m.material_id !== materialId)
    );
  };

  const handleSubmit = () => {
    const payload = {
      user_id: 1,
      hcp_id: parseInt(form.hcp_id),
      interaction_type_id: parseInt(form.interaction_type_id),
      interaction_date: form.interaction_date,
      interaction_time: form.interaction_time || null,
      topics_discussed: form.topics_discussed,
      attendees: form.attendees,
      materials: form.materials.map((m) => ({
        material_id: m.material_id,
        quantity: m.quantity,
      })),
      follow_up_required: form.follow_up_required,
      follow_up_notes: form.follow_up_notes,
      logged_via: 'form',
    };
    dispatch(logInteraction(payload));
  };

  const filteredMaterials = materials.filter((m) =>
    m.name.toLowerCase().includes(materialSearch.toLowerCase())
  );

  return (
    <div style={styles.container}>
      {/* Header */}
      <h2 style={styles.header}>Log HCP Interaction</h2>

      {/* Success / Error */}
      {success && (
        <div style={styles.successBanner}>
          ✅ Interaction logged successfully!{' '}
          <button style={styles.resetBtn} onClick={() => dispatch(resetForm())}>
            Log Another
          </button>
        </div>
      )}
      {error && (
        <div style={styles.errorBanner}>
          ❌ {typeof error === 'string' ? error : 'Something went wrong.'}
        </div>
      )}

      {/* Section: Interaction Details */}
      <p style={styles.sectionLabel}>Interaction Details</p>
      <div style={styles.row}>
        {/* HCP Name */}
        <div style={styles.field}>
          <label style={styles.label}>HCP Name</label>
          <select
            style={styles.input}
            value={form.hcp_id}
            onChange={(e) => handleChange('hcp_id', e.target.value)}
          >
            <option value="">Search or select HCP...</option>
            {hcps.map((hcp) => (
              <option key={hcp.id} value={hcp.id}>
                {hcp.full_name}
              </option>
            ))}
          </select>
        </div>
        {/* Interaction Type */}
        <div style={styles.field}>
          <label style={styles.label}>Interaction Type</label>
          <select
            style={styles.input}
            value={form.interaction_type_id}
            onChange={(e) => handleChange('interaction_type_id', e.target.value)}
          >
            <option value="">Select type...</option>
            {INTERACTION_TYPES.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Date & Time */}
      <div style={styles.row}>
        <div style={styles.field}>
          <label style={styles.label}>Date</label>
          <input
            type="date"
            style={styles.input}
            value={form.interaction_date}
            onChange={(e) => handleChange('interaction_date', e.target.value)}
          />
        </div>
        <div style={styles.field}>
          <label style={styles.label}>Time</label>
          <input
            type="time"
            style={styles.input}
            value={form.interaction_time}
            onChange={(e) => handleChange('interaction_time', e.target.value)}
          />
        </div>
      </div>

      {/* Attendees */}
      <div style={styles.fieldFull}>
        <label style={styles.label}>Attendees</label>
        <div style={styles.attendeeRow}>
          <input
            type="text"
            style={{ ...styles.input, flex: 1 }}
            placeholder="Enter name or search..."
            value={attendeeInput}
            onChange={(e) => setAttendeeInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAddAttendee()}
          />
          <button style={styles.addBtn} onClick={handleAddAttendee}>
            + Add
          </button>
        </div>
        <div style={styles.tagContainer}>
          {form.attendees.map((name, i) => (
            <span key={i} style={styles.tag}>
              {name}
              <button
                style={styles.tagRemove}
                onClick={() => handleRemoveAttendee(i)}
              >
                ×
              </button>
            </span>
          ))}
        </div>
      </div>

      {/* Topics Discussed */}
      <div style={styles.fieldFull}>
        <label style={styles.label}>Topics Discussed</label>
        <textarea
          style={styles.textarea}
          placeholder="Enter key discussion points..."
          value={form.topics_discussed}
          onChange={(e) => handleChange('topics_discussed', e.target.value)}
        />
        <span style={styles.hint}>
          💡 Summarize from Voice Note (Requires Consent)
        </span>
      </div>

      {/* Materials Shared */}
      <div style={styles.fieldFull}>
        <label style={styles.label}>Materials Shared / Samples Distributed</label>
        <div style={styles.attendeeRow}>
          <input
            type="text"
            style={{ ...styles.input, flex: 1 }}
            placeholder="🔍 Search/Add material..."
            value={materialSearch}
            onChange={(e) => setMaterialSearch(e.target.value)}
          />
        </div>
        {materialSearch && (
          <div style={styles.dropdown}>
            {filteredMaterials.length > 0 ? (
              filteredMaterials.map((m) => (
                <div
                  key={m.id}
                  style={styles.dropdownItem}
                  onClick={() => handleAddMaterial(m)}
                >
                  {m.name}
                </div>
              ))
            ) : (
              <div style={styles.dropdownItem}>No materials found</div>
            )}
          </div>
        )}
        {form.materials.length === 0 ? (
          <p style={styles.emptyText}>No materials added</p>
          ) : (
          <div style={styles.tagContainer}>
            {form.materials.map((m) => (
              <span key={m.material_id} style={styles.tag}>
                {m.name}
                <button
                  style={styles.tagRemove}
                  onClick={() => handleRemoveMaterial(m.material_id)}
                >
                  ×
                </button>
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Follow Up */}
      <div style={styles.fieldFull}>
        <label style={styles.checkboxRow}>
          <input
            type="checkbox"
            checked={form.follow_up_required}
            onChange={(e) =>
              handleChange('follow_up_required', e.target.checked)
            }
          />
          <span style={{ marginLeft: 8 }}>Follow-up Required</span>
        </label>
        {form.follow_up_required && (
          <textarea
            style={{ ...styles.textarea, marginTop: 8 }}
            placeholder="Enter follow-up notes..."
            value={form.follow_up_notes}
            onChange={(e) => handleChange('follow_up_notes', e.target.value)}
          />
        )}
      </div>

      {/* Submit */}
      <button
        style={loading ? styles.submitBtnDisabled : styles.submitBtn}
        onClick={handleSubmit}
        disabled={loading}
      >
        {loading ? 'Logging...' : '💾 Log Interaction'}
      </button>
    </div>
  );
}

// ─────────────────────────────────────────
// Styles
// ─────────────────────────────────────────
const styles = {
  container: {
    fontFamily: "'Inter', sans-serif",
    padding: '24px',
    backgroundColor: '#ffffff',
    borderRadius: '12px',
    height: '100%',
    overflowY: 'auto',
  },
  header: {
    fontSize: '18px',
    fontWeight: '600',
    color: '#1a1a2e',
    marginBottom: '16px',
  },
  sectionLabel: {
    fontSize: '13px',
    fontWeight: '600',
    color: '#6b7280',
    textTransform: 'uppercase',
    letterSpacing: '0.05em',
    marginBottom: '12px',
  },
  row: {
    display: 'flex',
    gap: '16px',
    marginBottom: '16px',
  },
  field: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
  },
  fieldFull: {
    marginBottom: '16px',
  },
  label: {
    fontSize: '13px',
    fontWeight: '500',
    color: '#374151',
    marginBottom: '6px',
  },
  input: {
    padding: '8px 12px',
    border: '1px solid #d1d5db',
    borderRadius: '8px',
    fontSize: '14px',
    color: '#111827',
    outline: 'none',
    fontFamily: "'Inter', sans-serif",
    backgroundColor: '#f9fafb',
  },
  textarea: {
    width: '100%',
    padding: '10px 12px',
    border: '1px solid #d1d5db',
    borderRadius: '8px',
    fontSize: '14px',
    color: '#111827',
    fontFamily: "'Inter', sans-serif",
    minHeight: '80px',
    resize: 'vertical',
    backgroundColor: '#f9fafb',
    boxSizing: 'border-box',
  },
  hint: {
    fontSize: '12px',
    color: '#3b82f6',
    cursor: 'pointer',
    marginTop: '4px',
    display: 'block',
  },
  attendeeRow: {
    display: 'flex',
    gap: '8px',
    alignItems: 'center',
  },
  addBtn: {
    padding: '8px 14px',
    backgroundColor: '#3b82f6',
    color: '#fff',
    border: 'none',
    borderRadius: '8px',
    cursor: 'pointer',
    fontSize: '13px',
    fontFamily: "'Inter', sans-serif",
  },
  tagContainer: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '8px',
    marginTop: '8px',
  },
  tag: {
    backgroundColor: '#eff6ff',
    color: '#1d4ed8',
    padding: '4px 10px',
    borderRadius: '20px',
    fontSize: '13px',
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
  },
  tagRemove: {
    background: 'none',
    border: 'none',
    cursor: 'pointer',
    color: '#1d4ed8',
    fontSize: '14px',
    padding: 0,
  },
  dropdown: {
    border: '1px solid #d1d5db',
    borderRadius: '8px',
    backgroundColor: '#fff',
    marginTop: '4px',
    boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
  },
  dropdownItem: {
    padding: '10px 14px',
    fontSize: '14px',
    cursor: 'pointer',
    color: '#111827',
  },
  emptyText: {
    fontSize: '13px',
    color: '#9ca3af',
    marginTop: '8px',
  },
  checkboxRow: {
    display: 'flex',
    alignItems: 'center',
    fontSize: '14px',
    color: '#374151',
    cursor: 'pointer',
  },
  submitBtn: {
    width: '100%',
    padding: '12px',
    backgroundColor: '#2563eb',
    color: '#fff',
    border: 'none',
    borderRadius: '8px',
    fontSize: '15px',
    fontWeight: '600',
    cursor: 'pointer',
    fontFamily: "'Inter', sans-serif",
    marginTop: '8px',
  },
  submitBtnDisabled: {
    width: '100%',
    padding: '12px',
    backgroundColor: '#93c5fd',
    color: '#fff',
    border: 'none',
    borderRadius: '8px',
    fontSize: '15px',
    fontWeight: '600',
    cursor: 'not-allowed',
    fontFamily: "'Inter', sans-serif",
    marginTop: '8px',
  },
  successBanner: {
    backgroundColor: '#d1fae5',
    color: '#065f46',
    padding: '12px 16px',
    borderRadius: '8px',
    marginBottom: '16px',
    fontSize: '14px',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  errorBanner: {
    backgroundColor: '#fee2e2',
    color: '#991b1b',
    padding: '12px 16px',
    borderRadius: '8px',
    marginBottom: '16px',
    fontSize: '14px',
  },
  resetBtn: {
    background: 'none',
    border: '1px solid #065f46',
    borderRadius: '6px',
    padding: '4px 10px',
    cursor: 'pointer',
    fontSize: '13px',
    color: '#065f46',
  },
};