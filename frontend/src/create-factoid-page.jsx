import { useState, useEffect } from "react";
import { Spacer, Spinner } from './util/common';
import { TextInputControl, NumberInputControl, 
    SelectionControl, SubmitBtnControl } from "./util/formcontrols";
import { getDisciplines } from "./scripts/loaddisciplines";
import createFactoid from "./scripts/createfactoid";

import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import 'katex/dist/katex.css';
import { useLocation, useNavigate } from "react-router-dom";

async function onFormSubmit(navigate) {
    const name = document.getElementById("name").value;
    const discipline = document.getElementById("discipline").value;
    const module = Number.parseInt(document.getElementById("module").value);
    const content = document.getElementById("content").value;

    const id = await createFactoid(name, discipline, module, content);
    navigate(`/factoid/${id}`);
}

function LiveMarkdownEditor() {
    const [md, setMd] = useState("");

    return <>
        <textarea id="content" name="content" required={true}
            value={md} onChange={(e) => setMd(st => e.target.value)}
            placeholder="Код Markdown..."></textarea>
        <Spacer />
        <div className="markdown">
            <Markdown 
                remarkPlugins={[remarkMath, remarkGfm]} 
                rehypePlugins={[rehypeKatex]}>
                {md}
            </Markdown>
        </div>
    </>;
}

export default function CreateFactoidApp() {
    const nav = useNavigate();
    const loc = useLocation();

    const preselectId = loc.state.discipline;

    const [disciplinesList, setDisciplinesList] = useState(undefined);

    useEffect(() => {
        async function createFactoidPageInit() {
            setDisciplinesList((await getDisciplines()).map(d => {
                return {name: d.id, displayName: d.name}
            }));
        }
        createFactoidPageInit();
    }, []);

    if (disciplinesList === undefined) {
        return <main>
            <h1>Загрузка...</h1>
            <Spinner />
        </main>;
    }

    document.title = "Добавить знания";

    return <main>
        <h1>Добавить знания</h1>
        <form onSubmit={(e) => {e.preventDefault(); onFormSubmit(nav);}}>
            <TextInputControl id="name" label="Название" required={true}/>
            <SelectionControl id="discipline" label="Дисциплина" 
                selection={disciplinesList === undefined ? ["Загрузка..."] : disciplinesList} 
                preselected={preselectId} />
            <NumberInputControl id="module" label="Модуль" required={true} min={1} />
            <Spacer />
            <LiveMarkdownEditor />
            <SubmitBtnControl />
        </form>
    </main>;
}