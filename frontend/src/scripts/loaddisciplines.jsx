import DisciplineCard from "../util/disciplinecards";
import { apiQuery } from "../util/apireq";

export async function getDisciplines() {
    const disciplinesKey = "disciplines"
    if (!sessionStorage.getItem(disciplinesKey)) {
        const disciplines = await apiQuery("/disciplines/list");
        if (!disciplines) return null;
        sessionStorage.setItem(disciplinesKey, JSON.stringify(disciplines));
        console.log("Дисциплины обновлены");
        return disciplines;
    }
    return JSON.parse(sessionStorage.getItem(disciplinesKey));
}

export function renderDisciplines(disciplines, filter) {
    if (!disciplines?.length) {
        return <p>Дисциплин нет</p>;
    }
    const filteredDiscips = disciplines.filter((d) => true);

    const discipItems = filteredDiscips.map(d => (
        <DisciplineCard
            key={d.id}
            id={d.id}
            name={d.name}
            teacher={d.teacher}
        />
    ));

    return <>{discipItems}</>;
}