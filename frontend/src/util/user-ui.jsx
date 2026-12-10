import { useNavigate } from "react-router-dom";
import { CloseBtn } from "./common";

export function UserPanel({ panelRef }) {
    const navigate = useNavigate();

    function closePanel() {
        panelRef.current.classList.remove("open");
    }

    function closeAndNav(to) {
        closePanel();
        navigate(to);
    }

    return <div className="user-popup" ref={panelRef}>
        <div>
            <div>
                <a onClick={() => closeAndNav("/user")}>
                    <h3>Пользователь</h3>
                </a>
                <CloseBtn onClose={closePanel} />
            </div>
            <a onClick={() => closeAndNav("/user/settings")}>Настройки</a>
            <a onClick={() => closeAndNav("/user/logout")}>Выйти</a>
        </div>
    </div>;
}