import { useState, useEffect } from "react";
import { Spacer, Spinner } from "./util/common";
import Markdown from "react-markdown";
import remarkMath from "remark-math";
import remarkGfm from "remark-gfm";
import rehypeKatex from "rehype-katex";
import { apiQuery } from "./util/apireq";
import { getDisciplines } from "./scripts/loaddisciplines";
import "katex/dist/katex.css";
import { Link, useParams } from "react-router-dom";
import { getLinkNames } from "./scripts/loadfactoids";

import './style/factoidstyle.css';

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

async function getLinks(factoid) {
    console.log(factoid.links.length)
    if (!factoid.links.length) return [];

    const linkIds = factoid.links.join(";");

    const names = await getLinkNames(linkIds);
    return names.data;
}

function ConnectedLinks({ links }) {
    return <>
        <Spacer />
        <h3>Связанные термины</h3>
        <ul>
            { links.map(({ id, name }) => <li key={id}><a href={`/factoid/${id}`}>{name}</a></li>)}
        </ul>
    </>
}

export default function FactoidApp() {
    const params = useParams();
    const id = params.id;

    const [factoid, setFactoid] = useState(undefined);
    const [name, setName] = useState(undefined);
    const [links, setLinks] = useState(undefined);

    useEffect(() => {
        async function factoidPageInit() {
            const factoidData = await getFactoidData(id);
            const disciplineName = await getDisciplineName(factoidData);
            const links = await getLinks(factoidData);

            setFactoid(factoidData);
            setName(disciplineName);
            setLinks(links);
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
        <article>
            <Markdown 
                remarkPlugins={[remarkMath, remarkGfm]}
                rehypePlugins={[rehypeKatex]}
                components={{
                    // a(props) {
                    //     const {href, ...rest} = props;
                    //     return <Link to={href} {...rest}></Link>; 
                    // }
                }}
                >{factoid.content}
            </Markdown>
        </article>
        {links.length
            ?
            <ConnectedLinks links={links} />
            :
            <></>
        }
    </main>;
}