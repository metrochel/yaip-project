import { apiQuery } from "../util/apireq";
import { ModuleSection } from "../util/factoidcards";

export async function getFactoids(discipline) {
    return await apiQuery(`/factoid/list?discipline=${discipline}`);
}

export async function getLinkNames(ids) {
    return await apiQuery(`/factoid/get-bulk-names?ids=${ids}`);
}

export function renderFactoids(factoids) {
    if (!factoids.length) {
        return <p>Знаний нет</p>;
    }

    const factoidList = factoids.map((fcs, idx) => 
        <ModuleSection key={idx} moduleNo={idx + 1} factoids={fcs} />);

    return <>{factoidList}</>;
}