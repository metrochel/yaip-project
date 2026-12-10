import { useState, useEffect } from "react";
import { Spacer, Spinner, CaptionBtns } from "./util/common";
import { getTests, renderTests } from './scripts/loadtests';
import { useNavigate } from "react-router-dom";

function addTestRedirect(navigate) {
    navigate("/create-test");
}

function UpcomingTestsHeader() {
    const navigate = useNavigate();

    return (
        <div className="caption">
            <h2>Предстоящие</h2>
            <CaptionBtns addOnClick={() => addTestRedirect(navigate)} />
        </div>
    )
}

function CompletedTestsHeader() {
    const navigate = useNavigate();

    return (
        <div className="caption">
            <h2>Прошедшие</h2>
            <CaptionBtns addOnClick={() => addTestRedirect(navigate)} />
        </div>
    );
}

export default function TestsApp() {
    const [tests, setTests] = useState(undefined);

    useEffect(() => {
        async function testsPageInit() {
            setTests(await getTests());
        }
        testsPageInit();
    }, []);

    const upcomingFilter = {
        dueOnly: true
    };

    const completeFilter = {
        pastOnly: true
    };

    document.title = "Тесты";

    return <main>
        <h1>Тесты</h1>
        <UpcomingTestsHeader />
        <section id="upcoming-tests">
            {tests === undefined ?
                <Spinner />
                :
                renderTests(tests, upcomingFilter)
            }
        </section>
        <Spacer />
        <CompletedTestsHeader />
        <section id="completed-tests">
            {tests === undefined ?
                <Spinner />
                :
                renderTests(tests, completeFilter)
            }
        </section>
    </main>;
}