import { Phone } from "lucide-react";

function Header() {
  return (
    <header className="header">
      <div className="brand">
        <div className="brand-icon">
          <Phone size={20} />
        </div>

        <span>Interview Agent</span>
      </div>

      <span className="header-label">AI Interview System</span>
    </header>
  );
}

export default Header;
