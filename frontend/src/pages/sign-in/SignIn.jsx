import { Link, useNavigate } from "react-router-dom";
import { useState } from "react";
import { useAuth } from "../../context/AuthContext.js";
import { ErrorMessage } from "../../components/ErrorMessage.jsx";
import "./signIn.scss";

export function SignIn() {
  const { login } = useAuth();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);

  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <section className="sign-in">
      <div className="container">
        <div className="sign-in__wrapper">
          <h5>Sign In</h5>

          <form className="sign-in__form" onSubmit={handleSubmit}>
            <div className="sign-in__form-inputs">
              <input
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="sign-in__form-input"
                type="email"
                placeholder="Email"
              />
              <input
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="sign-in__form-input"
                type="password"
                placeholder="Password"
              />
            </div>

            <div className="sign-in__form-additional">
              <div className="sign-in__form-checkbox">
                <input type="checkbox" />
                <p>Remember me</p>
              </div>

              <Link>
                <p>Forget Password</p>
              </Link>
            </div>
            {error && <ErrorMessage text={error} />}
            <button className="button">Login</button>
          </form>

          <p className="sign-in__additional">
            Don’t have account? <Link to="/signUp">Register</Link>
          </p>
        </div>
      </div>
    </section>
  );
}
