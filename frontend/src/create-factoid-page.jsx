import { useState, useEffect } from "react";
import { Spacer, OrSpacer, Spinner } from './util/common';
import { TextInputControl, NumberInputControl, 
    SelectionControl, SubmitBtnControl, 
    DragDropFileControl} from "./util/formcontrols";
import { getDisciplines } from "./scripts/loaddisciplines";
import createFactoid from "./scripts/createfactoid";
import './style/addknowstyle.css';

import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import 'katex/dist/katex.css';

import { useLocation, useNavigate } from "react-router-dom";
import uploadFiles from "./scripts/sendfiles";

async function onFormSubmitSingle(navigate) {
    const name = document.getElementById("name").value;
    const discipline = document.getElementById("discipline").value;
    const module = Number.parseInt(document.getElementById("module").value);
    const content = document.getElementById("content").value;

    const id = await createFactoid(name, discipline, module, content);
    navigate(`/factoid/${id}`);
}

async function onFormSubmitMultiple(navigate, files) {
    console.log(files);
    const markdownFiles = files.filter((f) => f.type == "text/markdown");
    const imageFiles = files.filter((f) => f.type.startsWith("image/"));

    uploadFiles(markdownFiles, imageFiles);
}

function DisciplineSelect({ disciplinesList, preselectId }) {
    return <SelectionControl id="discipline" label="Дисциплина" 
            selection={disciplinesList === undefined ? ["Загрузка..."] : disciplinesList} 
            preselected={preselectId} />;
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

function SingleKnowledgeForm({ disciplinesList, preselectId }) {
    const nav = useNavigate();

    return <form onSubmit={(e) => { e.preventDefault(); onFormSubmitSingle(nav); }}>
        <h3>Единица знания</h3>
        <TextInputControl id="name" label="Название" required={true}/>
        <DisciplineSelect disciplinesList={disciplinesList} preselectId={preselectId} />
        <NumberInputControl id="module" label="Модуль" required={true} min={1} />
        <Spacer />
        <LiveMarkdownEditor />
        <SubmitBtnControl />
    </form>;
}

function MultiKnowParsingRules() {
    return <div className="multi-know-rules">
        <p>При добавлении знаний посредством файлов необходимо придерживаться определённых правил для правильной обработки системой:</p>
        <ul>
            <li>Принимаются только Markdown-файлы с расширением .md.</li>
            <li>Модули должны быть выделены заголовком 1 уровня, определения и теоремы - заголовком 4 уровня.</li>
            <li>Заголовок для знания обязан содержать название определения или теоремы.</li>
            <li>Разрешается использование ссылок на определения в стиле Obsidian, в том числе на другие дисциплины,
                при условии, что эти дисциплины существуют в базе знаний.
            </li>
            <li>Разрешается вложение изображений в знания, эти изображения требуется приложить отдельно.
                Имена файлов приложенных изображений должны чётко совпадать с используемыми в знаниях
                (путь не имеет значения, только название файла).
            </li>
        </ul>
    </div>
}

function MultipleKnowledgeForm({ disciplinesList, preselectId }) {
    const nav = useNavigate();
    const [files, setFiles] = useState([]);

    return <form onSubmit={(e) => { e.preventDefault(); onFormSubmitMultiple(nav, files); }}>
        <h3>Файл знаний</h3>
        <DisciplineSelect disciplinesList={disciplinesList} preselectId={preselectId} />
        <DragDropFileControl id="knowledge-file" label="Файлы со знаниями"
            onChange={setFiles}
            multiple={true}
            files={files} />
        <MultiKnowParsingRules />
        <SubmitBtnControl />
    </form>
}

export default function CreateFactoidApp() {
    const nav = useNavigate();
    const loc = useLocation();

    const preselectId = loc.state ? loc.state.discipline : undefined;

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
        <SingleKnowledgeForm disciplinesList={disciplinesList} preselectId={preselectId} />
        <OrSpacer />
        <MultipleKnowledgeForm disciplinesList={disciplinesList} preselectId={preselectId} />
    </main>;
}