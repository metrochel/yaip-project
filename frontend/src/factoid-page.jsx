import { useState, useEffect } from "react";
import { Spacer, Spinner } from "./util/common";
import Markdown from "react-markdown";
import remarkMath from "remark-math";
import remarkGfm from "remark-gfm";
import rehypeKatex from "rehype-katex";
import { apiQuery } from "./util/apireq";
import { getDisciplines } from "./scripts/loaddisciplines";
import "katex/dist/katex.css";
import { useParams } from "react-router-dom";

async function getFactoidData(id) {
    const data = apiQuery(`/factoid/get?id=${id}`);
    if (!data) {
        return undefined;
    }

    return data;
}

async function getDisciplineName(factoid) {
    const id = factoid.discipline;

    if (!sessionStorage.getItem("disciplines")) {
        await getDisciplines();
    }

    const disciplinesList = JSON.parse(sessionStorage.getItem("disciplines"));
    for (const discipline of disciplinesList) {
        if (discipline.id === id) {
            return discipline.name;
        }
    }

    return undefined;
}

export default function FactoidApp() {
    const params = useParams();
    const id = params.id;

    const [factoid, setFactoid] = useState(undefined);
    const [name, setName] = useState(undefined);

    useEffect(() => {
        async function factoidPageInit() {
            const factoidData = await getFactoidData(id);
            const disciplineName = await getDisciplineName(factoidData);

            setFactoid(factoidData);
            setName(disciplineName);
        }
        factoidPageInit();
    }, []);

    if (!factoid || !name) {
        return <main>
            <h1>Загрузка...</h1>
            <Spinner />
        </main>
    }

    document.title = factoid.name;

    return <main>
        <h1>{factoid.name}</h1>
        <h3>{name}</h3>
        <h3>Модуль {factoid.module}</h3>
        <Spacer />
        {!factoid.content ?
            <Spinner />
            :
            <Markdown 
                remarkPlugins={[remarkMath, remarkGfm]}
                rehypePlugins={[rehypeKatex]}>{factoid.content}
            </Markdown>
        }
    </main>;
}