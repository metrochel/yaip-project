import { useState, useEffect, useRef } from "react";
import { Spacer, OrSpacer, Spinner } from './util/common';
import { TextInputControl, NumberInputControl, 
    SelectionControl, SubmitBtnControl, 
    DragDropFileControl} from "./util/formcontrols";
import { getDisciplines } from "./scripts/loaddisciplines";
import createFactoid from "./scripts/createfactoid";
import './style/addknowstyle.css';
import './style/popupstyle.css';

import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import 'katex/dist/katex.css';

import { useLocation, useNavigate } from "react-router-dom";
import { uploadMarkdownFile, uploadImageFile } from "./scripts/sendfiles";

async function onFormSubmitSingle(navigate) {
    const name = document.getElementById("name").value;
    const discipline = document.getElementById("discipline-single").value;
    const module = Number.parseInt(document.getElementById("module").value);
    const content = document.getElementById("content").value;

    const id = await createFactoid(name, discipline, module, content);
    navigate(`/factoid/${id}`);
}

async function onFormSubmitMultiple(navigate, files) {
    const discipline = document.getElementById("discipline-multiple").value;
    const markdownFiles = files.filter((f) => f.type == "text/markdown");
    const imageFiles = files.filter((f) => f.type.startsWith("image/"));

    const pendingImgs = await uploadFiles(discipline, markdownFiles, imageFiles);
    console.log(pendingImgs);
}

async function onFormSubmitImages(navigate, images, ref) {
    const discipline = document.getElementById("discipline-multiple").value;
    await uploadFiles(undefined, [], images);
    // navigate(`/discipline/${discipline}`);
}

function DisciplineSelect({ id, disciplinesList, preselectId }) {
    return <SelectionControl id={`discipline-${id}`} label="Дисциплина" 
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
        <DisciplineSelect id="single" disciplinesList={disciplinesList} preselectId={preselectId} />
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


function NeededMoreFilesText({ fnames }) {
    if (!fnames.length) {
        return <p className="success-text">Все файлы приложены</p>
    }
    return <>
        <p className="fail-text">Не хватает файлов:</p>
        <ul className="fail-text">
            {fnames.map((fname) => <li key={fname}>{fname}</li>)}
        </ul>
    </>
}

function NeededMoreFilesPopup({ fnames, onSubmitImgs }) {
    const [files, setFiles] = useState([]);
    const navigate = useNavigate();

    const neededFnames = fnames.filter((fname) => !files.some((file) => file.name == fname));
    const providedFiles = fnames.map((fname) => files.find((file) => file.name == fname));
    const allSelected = neededFnames.length == 0;

    return <form onSubmit={(e) => { e.preventDefault(); onSubmitImgs(providedFiles); }}>
        <h2>Нужно больше файлов</h2>
        <p>Markdown-файлы обработаны, из них успешно извлечены знания.
        <br /> В некоторых знаниях фигурировали изображения, которые не были приложены.
        <br /> Приложите их здесь.</p>
        <NeededMoreFilesText fnames={neededFnames} />
        <DragDropFileControl id="images-control" label="Изображения"
            onChange={setFiles}
            multiple={true}
            files={files}
            imagesOnly={true} />
        <SubmitBtnControl disabled={!allSelected} />
    </form>;
}

function UploadingPopup({ filename, progress }) {
    return <>
        <h2>Загрузка...</h2>
        <div className="upload-file-progress">
            <p>Загрузка файла {filename}...</p>
            <progress max={1} value={progress} />
        </div>
    </>
}

function FilesPopup({ files, start }) {
    const [state, setState] = useState({
        uploading: true,
        file: undefined,
        needs: []
    });
    const navigate = useNavigate();

    const mdFiles = files.filter((file) => file.type == "text/markdown");
    const imgs = files.filter((file) => file.type.startsWith("image/"));
    const [discipline, setDiscipline] = useState(null);

    async function uploadImgFiles(images) {
        let newState = state;
        for (let i = 0; i < images.length; i++) {
            const file = images[i];
            newState = {...newState, uploading: true, file: file.name, progress: (i + 1) / images.length};
            setState(newState);
            console.log(file);
            await uploadImageFile(file);
        }
    }

    async function onImgsSubmit(images) {
        await uploadImgFiles(images);
        navigate(`/discipline/${discipline}`);
    }

    useEffect(() => {
        if (!start) return;
        setDiscipline(Number.parseInt(document.getElementById("discipline-multiple").value));
        
        async function uploadMdFiles() {
            let newState = state;
            for (let i = 0; i < mdFiles.length; i++) {
                const file = mdFiles[i];
                newState = {...newState, file: file.name, progress: (i + 1) / mdFiles.length};
                setState(newState);
                const fileNeeds = await uploadMarkdownFile(discipline, file);
                newState = {...newState, needs: [...newState.needs, ...fileNeeds]};
                setState(newState);
            }
            return newState.needs;
        }

        function sortImgFiles(needs) {
            const neededProvided = [], notProvided = [];
            needs.forEach((fname) => {
                const file = imgs.find((f) => f.name === fname);
                if (file != undefined)
                    neededProvided.push(file);
                else
                    notProvided.push(fname);
            });
            return [neededProvided, notProvided];
        }

        async function runUpload() {
            let newState = state;
            const needs = await uploadMdFiles();
            const [neededProvided, notProvided] = sortImgFiles(needs);
            await uploadImgFiles(neededProvided);
            newState = {uploading: false, file: undefined, needs: notProvided};
            setState(newState);

            if (!notProvided.length) {
                navigate(`/discipline/${discipline}`);
                return;
            }
        }
        runUpload();
    }, [start]);

    const neededMoreImgs = !state.uploading && state.needs.length > 0;

    return <div className={`popup${start ? " open" : ""}`}>
        <div className="popup-block">
            { state.uploading ? <UploadingPopup filename={state.file} progress={state.progress} /> : <></>}
            { neededMoreImgs  ? <NeededMoreFilesPopup fnames={state.needs} onSubmitImgs={onImgsSubmit} /> : <></>}
        </div>
    </div>;
}

function MultipleKnowledgeForm({ disciplinesList, preselectId, files, onChange, begin }) {
    const nav = useNavigate();

    return <form onSubmit={(e) => { e.preventDefault(); begin(); }}>
        <h3>Файл знаний</h3>
        <DisciplineSelect id="multiple" disciplinesList={disciplinesList} preselectId={preselectId} />
        <DragDropFileControl id="knowledge-file" label="Файлы со знаниями"
            onChange={onChange}
            multiple={true}
            imagesOnly={false}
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
    const [files, setFiles] = useState([]);
    const [start, setStart] = useState(false);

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

    return <>
        <FilesPopup files={files} start={start} />
        <main>
            <h1>Добавить знания</h1>
            <SingleKnowledgeForm disciplinesList={disciplinesList} preselectId={preselectId} />
            <OrSpacer />
            <MultipleKnowledgeForm disciplinesList={disciplinesList} preselectId={preselectId}
                files={files} onChange={setFiles} begin={() => setStart(true)} />
        </main>
    </>;
}