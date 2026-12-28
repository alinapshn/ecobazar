import "./errorMessage.scss";

export function ErrorMessage({ text }) {
  return (
    <div className="error-message" role="alert">
      <span className="error-message__icon">!</span>
      <p>{text}</p>
    </div>
  );
}
