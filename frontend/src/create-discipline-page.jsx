import { StrictMode } from 'react';
import { Header, Footer, Spacer } from './util/common';
import { createRoot } from 'react-dom/client';
import { TextInputControl, SubmitBtnControl } from './util/formcontrols';
import createDiscipline from './scripts/creatediscipline';
import { useNavigate } from 'react-router-dom';

async function onFormSubmit(navigate) {
    const name = document.getElementById("name").value;
    const teacher = document.getElementById("teacher").value;

    const id = await createDiscipline(name, teacher);
    navigate(`/discipline/${id}`);
}

export default function CreateDisciplineApp() {
    const nav = useNavigate();

    document.title = "Создать дисциплину";

    return <main>
        <h1>Создать дисциплину</h1>
        <Spacer />
        <form onSubmit={(e) => {e.preventDefault(); onFormSubmit(nav);}}>
            <TextInputControl id="name" label="Имя дисциплины" required={true} />
            <TextInputControl id="teacher" label="Преподаватель" required={true} />
            <SubmitBtnControl />
        </form>
    </main>;
}