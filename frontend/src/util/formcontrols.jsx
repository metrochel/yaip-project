import { useState } from 'react';
import '../style/formstyle.css';
import { CloseBtn } from './common';

export function TextInputControl({id, label, required, ref, onChange}) {
    return <div className="form-box">
        <label htmlFor={id}>{label}</label>
        <input type="text" id={id} name={id} required={required} ref={ref} onChange={onChange}></input>
        {required ? <p>Обязательно для заполнения</p> : <></>}
    </div>;
}

export function NumberInputControl({id, label, required, min, max, onChange}) {
    return <div className="form-box">
        <label htmlFor={id}>{label}</label>
        <input type="number" id={id} name={id} required={required}
            min={min} max={max} onChange={onChange}></input>
    </div>;
}

export function DateInputControl({id, label, required}) {
    return <div className="form-box">
        <label htmlFor={id}>{label}</label>
        <input type="date" id={id} name={id} required={required}></input>
    </div>;
}

export function SelectionControl({id, label, selection, preselected}) {
    const selectItems = selection.map(element => {
        if (!element.displayName) element.displayName = element.name;
        return (
            <option 
                key={element.name}
                value={element.name} 
                >{element.displayName}</option>
        );
    });

    return <div className="form-box">
        <label htmlFor={id}>{label}</label>
        <select id={id} defaultValue={preselected} name={id}>
            {selectItems}
        </select>
    </div>;
}

export function SliderInputControl({id, label, min, max}) {
    return <div className="form-box">
        <label htmlFor={id}>{label}</label>
        <div>
            <label>{min}</label>
            <input id={id} name={id} type="range" min={min} max={max} step={1} />
            <label>{max}</label>
        </div>
    </div>
}

function DragDropFile({ file, onRemove }) {
    return <div className="drag-drop-file">
        <p>{file.name}</p>
        <CloseBtn onClose={() => onRemove(file)} />
    </div>
}

export function DragDropFileControl({ id, onChange, multiple, files, imagesOnly=false }) {
    function addFiles(newFiles) {
        onChange([...files, ...newFiles]);
    }

    function removeFile(file) {
        const idx = files.indexOf(file);
        if (idx == -1) return;

        const newFiles = [...(files.slice(0, idx)), ...(files.slice(idx + 1))];
        onChange(newFiles);
    }

    async function selectFile() {
        let types = [{
            description: "Изображения",
            accept: {
                "image/*": ['.jpg', '.png', '.jpeg', '.svg']
            }
        }];
        if (!imagesOnly) {
            types.push({
                description: "Документы",
                accept: {
                    "text/markdown": ['.md']
                }
            });
            types = types.reverse()
        }
        const selectedFiles = await window.showOpenFilePicker({
            types: types,
            multiple: multiple
        });

        const addedFiles = [];
        for (const fileHandle of selectedFiles) {
            const file = await fileHandle.getFile();

            if (file.type != "text/markdown" && !file.type.startsWith("image/"))
                continue;
            if (imagesOnly && !file.type.startsWith("image/")) 
                continue;
            
            addedFiles.push(file);
        }

        addFiles(addedFiles);
    }

    function onDrop(e) {
        e.preventDefault();
        e.stopPropagation();

        const transfer = e.dataTransfer;
        const addedFiles = transfer.files;

        const addedFilesList = [];
        for (const file of addedFiles) {
            if (!(file.type == "text/markdown" || file.type != "text/plain" || file.type.startsWith("image")))
                continue;

            addedFilesList.push(file);
        }
        
        addFiles(addedFilesList);
    }

    return <div className="drag-drop-box" type="button"
        onDragEnter={(e) => {e.preventDefault(); e.stopPropagation();}}
        onDragOver={(e) => {e.preventDefault(); e.stopPropagation();}}
        onDrop={onDrop}>
        {files.map((f) => <DragDropFile key={f.name} file={f} onRemove={removeFile} />)}
        <p className="add-files-text">Перетащите сюда файлы <br />
            или нажмите <a onClick={selectFile}>здесь</a>, 
            чтобы добавить ещё</p>
    </div>
}

export function SubmitBtnControl({ disabled=false }) {
    return <button type="submit" disabled={disabled}>Отправить</button>;
}