import TestCard from '../util/testcards';
import { apiQuery } from '../util/apireq';
import { unsignedDaysStr } from '../util/commonfuncs';

export async function getTests() {
    const testsKey = "tests";
    if (!sessionStorage.getItem(testsKey)) {
        const tests = await apiQuery("/tests/list");
        if (!tests) return null;
        sessionStorage.setItem(testsKey, JSON.stringify(tests));
        console.log("Тесты обновлены");
        return tests;
    }
    return JSON.parse(sessionStorage.getItem(testsKey));
}

export function renderTests(tests, filter) {
    if (!tests?.length) {
        return <p>Тестов нет</p>;
    }

    console.log(filter);

    const filteredTests = tests.filter(t =>
        (filter.pastOnly ? t.due < Date.now() : true) && 
        (filter.dueOnly ? t.due > Date.now() : true) && 
        (filter.passed ? t.passed : true) && 
        (filter.failed ? t.failed : true) && 
        (filter.discipline != undefined ? t.discipline === filter.discipline : true)
    )
        .sort((a, b) => Math.abs(a.due) - Math.abs(b.due));

    if (!filteredTests.length) {
        return <p>Тестов нет</p>;
    }

    const testItems = filteredTests.map(test => 
    <TestCard 
        key={test.id} 
        id={test.id}
        name={test.name} 
        discipline={test.discipline} 
        due={unsignedDaysStr(test.due)} 
        grade={test.grade}
        maxGrade={test.maxGrade}
        passed={test.passed}
        allowedEdit={filter.allowedEdit} 
        />);
    return <>{testItems}</>;
}