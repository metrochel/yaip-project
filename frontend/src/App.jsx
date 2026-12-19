import { BrowserRouter, Routes, Route, Router } from "react-router-dom";
import { Header, Footer } from "./util/common";
import { StrictMode, ViewTransition } from "react";

import MainApp from "./index";
import TestsApp from "./tests-page";
import KnowledgeApp from "./knowledge-page";
import FactoidApp from "./factoid-page";
import TestApp from "./test-page";
import DisciplineApp from "./discipline-page";
import CreateDisciplineApp from "./create-discipline-page";
import CreateFactoidApp from "./create-factoid-page";
import CreateTestApp from "./create-test-page";
import QuizApp from "./quiz-page";
import QuizCompleteApp from "./quiz-complete-page";
import { createRoot } from "react-dom/client";

export default function App() {
    return <ViewTransition enter="auto" exit="auto">
        <BrowserRouter>
            <Header />
            <Routes>
                <Route index element={<MainApp />} />
                
                <Route path="test">
                    <Route index element={<TestsApp />} />
                    <Route path=":id" element={<TestApp />} />
                </Route>
                
                <Route path="discipline">
                    <Route index element={<KnowledgeApp />} />
                    <Route path=":id" element={<DisciplineApp />} />
                </Route>

                <Route path="factoid/:id" element={<FactoidApp />} />
                
                <Route path="create-test" element={<CreateTestApp />} />
                <Route path="create-discipline" element={<CreateDisciplineApp />} />
                <Route path="create-factoid" element={<CreateFactoidApp />} />
                
                <Route path="quiz" element={<QuizApp />} />
                <Route path="quiz-complete" element={<QuizCompleteApp />} />
            </Routes>
            <Footer />
        </BrowserRouter>
    </ViewTransition>;
}

createRoot(document.body).render(
    <StrictMode>
        <App />
    </StrictMode>
);