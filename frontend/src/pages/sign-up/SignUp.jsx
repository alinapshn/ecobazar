import { Link, useNavigate } from "react-router-dom";
import { useState } from "react";
import { useAuth } from "../../context/AuthContext.js";
import { registerUser } from "../../api/auth.js";
import { ErrorMessage } from "../../components/ErrorMessage.jsx";
import "./signUp.scss";

export function SignUp() {
  const { login } = useAuth();

  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (password !== confirmPassword) {
      setError("passwords do not match");
      return;
    }

    try {
      await registerUser(email, password);
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <section className="sign-up">
      <div className="container">
        <div className="sign-up__wrapper">
          <h5>Create Account</h5>

          <form className="sign-up__form" onSubmit={handleSubmit}>
            <div className="sign-up__form-inputs">
              <input
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="sign-up__form-input"
                type="email"
                placeholder="Email"
              />
              <input
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={8}
                className="sign-up__form-input"
                type="password"
                placeholder="Password"
              />
              <input
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
                minLength={8}
                className="sign-up__form-input"
                type="password"
                placeholder="Confirm Password"
              />
            </div>

            <div className="sign-up__form-checkbox">
              <input type="checkbox" />
              <p>Accept all terms & Conditions</p>
            </div>

            {error && <ErrorMessage text={error} />}
            <button className="button">Create Account</button>
          </form>

          <p className="sign-up__additional">
            Already have account? <Link to="/signIn"> Login</Link>
          </p>
        </div>
      </div>
    </section>
  );
}
