import { useState } from "react";
import { Plus } from "lucide-react";

function initialValue(field) {
  if (field.type === "number") return 0;
  if (field.type === "select") return field.options[0];
  if (field.type === "date") return new Date().toISOString().slice(0, 10);
  if (field.type === "datetime-local") return new Date().toISOString().slice(0, 16);
  return "";
}

function validateField(field, value) {
  if (field.type === "number") {
    const numValue = Number(value);
    if (isNaN(numValue)) return `Please enter a valid number`;
    if (field.min !== undefined && numValue < field.min) return `${field.label} must be at least ${field.min}`;
    if (field.max !== undefined && numValue > field.max) return `${field.label} must be at most ${field.max}`;
  }
  return "";
}

function normalize(fields, values) {
  return fields.reduce((payload, field) => {
    const value = values[field.name];
    if (field.type === "number") {
      const numValue = Number(value);
      if (field.min !== undefined && numValue < field.min) {
        throw new Error(`${field.label} must be at least ${field.min}`);
      }
      if (field.max !== undefined && numValue > field.max) {
        throw new Error(`${field.label} must be at most ${field.max}`);
      }
      payload[field.name] = numValue;
    } else {
      payload[field.name] = value;
    }
    return payload;
  }, {});
}

export function RecordForm({ title, fields, onSubmit }) {
  const [expanded, setExpanded] = useState(false);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [values, setValues] = useState(() =>
    fields.reduce((next, field) => ({ ...next, [field.name]: initialValue(field) }), {}),
  );

  function handleChange(name, value) {
    setValues((prev) => ({ ...prev, [name]: value }));
    const field = fields.find((f) => f.name === name);
    const error = field ? validateField(field, value) : "";
    setFieldErrors((prev) => ({ ...prev, [name]: error }));
    if (formError) setFormError("");
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError("");
    const newFieldErrors = {};
    fields.forEach((field) => {
      const error = validateField(field, values[field.name]);
      if (error) newFieldErrors[field.name] = error;
    });
    if (Object.keys(newFieldErrors).length > 0) {
      setFieldErrors(newFieldErrors);
      return;
    }
    setSaving(true);
    try {
      await onSubmit(normalize(fields, values));
      setExpanded(false);
      setValues(fields.reduce((next, field) => ({ ...next, [field.name]: initialValue(field) }), {}));
      setFieldErrors({});
      setFormError("");
    } catch (err) {
      setFormError(err.message || "Submission failed, please try again");
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className="form-panel">
      <button className="primary-action" type="button" onClick={() => setExpanded((current) => !current)}>
        <Plus size={16} />
        <span>{title}</span>
      </button>
      {expanded ? (
        <form className="record-form" onSubmit={handleSubmit}>
          {formError ? <div className="form-error">{formError}</div> : null}
          {fields.map((field) => (
            <label key={field.name} className={field.type === "textarea" ? "field span-2" : "field"}>
              <span>{field.label}</span>
              {field.type === "select" ? (
                <select
                  value={values[field.name]}
                  onChange={(event) => handleChange(field.name, event.target.value)}
                >
                  {field.options.map((option) => (
                    <option key={option} value={option}>
                      {option}
                    </option>
                  ))}
                </select>
              ) : field.type === "textarea" ? (
                <textarea
                  value={values[field.name]}
                  onChange={(event) => handleChange(field.name, event.target.value)}
                />
              ) : (
                <input
                  type={field.type}
                  value={values[field.name]}
                  min={field.min}
                  max={field.max}
                  onChange={(event) => handleChange(field.name, event.target.value)}
                  required
                />
              )}
              {fieldErrors[field.name] ? <span className="field-error">{fieldErrors[field.name]}</span> : null}
            </label>
          ))}
          <button className="submit-button" type="submit" disabled={saving}>
            {saving ? "Saving..." : "Save"}
          </button>
        </form>
      ) : null}
    </section>
  );
}
