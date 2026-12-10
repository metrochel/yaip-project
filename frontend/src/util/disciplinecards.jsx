import { useNavigate } from "react-router-dom";
import "../style/cardstyle.css";

function GoToDisciplineBtn({ disciplineId }) {
    const navigate = useNavigate();

    return <button onClick={() => navigate(`/discipline/${disciplineId}`)}>Перейти</button>;
}

export default function DisciplineCard({id, name, teacher, items}) {
    return (
        <div className="discipline-card">
            <h2>{name}</h2>
            <h3>{teacher}</h3>
            <GoToDisciplineBtn disciplineId={id} />
        </div>
    )
}