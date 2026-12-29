import "../style/mainpagestyle.css";
import "../style/buttonstyle.css";
import { UserPanel } from "./user-ui";
import { useRef } from "react";
import { Link } from "react-router-dom";

function TitleCard() {
    return <div className="title-card">
        <img src="/webassets/menu.svg" alt="Кнопка левой панели"/>
        <Link to="/">
            <h2 id="top">Имя проекта</h2>
        </Link>
    </div>;
}

function UserCard({ panelRef }) {
    const openPanel = function () {
        panelRef.current.classList.add("open");
    }

    return <>
        <div className="user-card">
            <img src="/webassets/profile.svg" alt="Аватар пользователя"/>
            <a onClick={openPanel}>Пользователь</a>
        </div>
    </>;
}

export function Header() {
    const panelRef = useRef(null);

    return <>
        <UserPanel panelRef={panelRef} />
        <header>
            <TitleCard />
            <UserCard panelRef={panelRef} />
        </header>
    </>;
}

export function Footer() {
    function scrollToTop() {
        document.querySelector("header").scrollIntoView({ behavior: "smooth" });
    }

    return (
        <footer>
            <div className="link-stack">
                <Link to="/">Главная</Link>
                <Link to="/test">Тесты</Link>
                <Link to="/discipline">База знаний</Link>
            </div>
            <a onClick={scrollToTop}>Наверх</a>
        </footer>
    );
}

export function Spacer() {
    return <div className="break">
        <span className="padding" />
    </div>;
}

export function OrSpacer() {
    return <div className="break">
        <span className="padding"/>
        <span className="middle-text">или</span>
        <span className="padding"/>
    </div>;
}

export function Spinner() {
    return <img src="/webassets/spinner.svg" className="spinner" alt="Загрузка..."></img>;
}

export function CaptionBtns({ addOnClick, filterOnClick }) {
    return (
        <div className="caption-btns">
            <button className="add-button">
                <img src="/webassets/add.svg" alt="Добавить" onClick={() => addOnClick()} />
            </button>
            <button className="filter-button" onClick={() => filterOnClick()}>
                <img src="/webassets/filter.svg" alt="Фильтр" />
            </button>
        </div>
    );
}

export function CloseBtn({ onClose }) {
    return (
        <button id="close-button" onClick={onClose} type="button">
            <img src="/webassets/close.svg" alt="Закрыть" />
        </button>
    );
}