// Render only at the transport boundary. Never pass this string to the
// reviewer, evidence index, model or follow-up memory as part of the answer.
export const FEEDBACK_FOOTER = '若觉得本次回复对你有益，可以回复【大拇指】，若不好，可以回复【摇食指】。';
const suffix = '\n\n' + FEEDBACK_FOOTER;

function body(text) {
  return String(text ?? '').replaceAll(FEEDBACK_FOOTER, '').trimEnd();
}

export function withFeedbackFooter(text) {
  const value = body(text);
  return value ? value + suffix : '';
}

export function splitFeedbackAnswer(text, splitForQQ) {
  // Reserve room before splitting so the footer stays on the last answer
  // segment, even if the answer is exactly at the QQ length limit.
  const parts = splitForQQ(body(text), 4000 - suffix.length);
  if (parts.length) parts[parts.length - 1] += suffix;
  return parts;
}
