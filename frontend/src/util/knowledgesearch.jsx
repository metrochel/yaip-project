import { useState } from 'react';
import { apiQuery } from './apireq';
import { getDisciplines } from '../scripts/loaddisciplines';
import '../style/searchstyle.css';
import { useNavigate } from 'react-router-dom';

async function runSearch(prompt) {
    if (!prompt) return [];
    let result = await apiQuery(`/factoid/search?prompt=${prompt}`);
    
    if (!sessionStorage.disciplines) {
        await getDisciplines();
    }

    const disciplines = JSON.parse(sessionStorage.disciplines);
    result.forEach(function (entry) {
        const discipline = disciplines.find((disc) => disc.id == entry.discipline);
        if (discipline === undefined) {
            entry.discipline = `<id ${entry.discipline}>`;
        } else {
            entry.discipline = discipline.name;
        }
    });
    return result;
}

function SearchResult({ resultData }) {
    const navigate = useNavigate();

    return <button type="button" className="search-result" onClick={(e) => navigate(`/factoid/${resultData.id}`)}>
        <h3>{resultData.name}</h3>
        <p>{resultData.discipline}</p>
    </button>
}

function SearchResults({ results }) {
    return <div className="search-results-block">
        {results.map((res) => <SearchResult key={res.id} resultData={res} />)}
    </div>
}

export default function Search() {
    const [prompt, setPrompt] = useState("");
    const [result, setResult] = useState([]);

    async function updateResult(prompt) {
        const newResult = await runSearch(prompt);
        setResult(newResult);
    }

    return <>
        <div className="search">
            <input type="text" placeholder="Поиск..." value={prompt} onChange={(e) => {setPrompt(e.target.value); updateResult(e.target.value);}} />
            <button type="button" id="search-button">Поиск</button>
        </div>
        <SearchResults results={result} />
    </>;
}