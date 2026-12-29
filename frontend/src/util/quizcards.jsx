import Markdown from 'react-markdown';
import '../style/quizstyle.css';
import { Spinner } from './common';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

function QuizMarkdown({ children }) {
    return <Markdown
        remarkPlugins={[remarkMath]}
        rehypePlugins={[rehypeKatex]}
        allowedElements={['p', 'em', 'strong', 'span', 'pre']}
        unwrapDisallowed={true}>
        {children}
    </Markdown>
}

export function QuestionPrompt({ question, quiz }) {
    const qData = quiz[question];
    if (qData === undefined) {
        return <Spinner />;
    }

    return <h3><QuizMarkdown>{qData.question}</QuizMarkdown></h3>;
}

export function Answer({ idx, answer, onAnswer, userAnswer, correct }) {
    const disabled = userAnswer != undefined;
    let className = "";
    if (userAnswer != undefined) {
        if (idx === correct)
            className = "correct-ans";
        else if (idx === userAnswer && userAnswer != correct) {
            className = "incorrect-ans";
        }
    }

    return <button className={className} onClick={() => onAnswer(idx)}
        disabled={disabled}>
        <QuizMarkdown>{answer}</QuizMarkdown>
    </button>;
}

export function AnswerPanel({ question, onAnswer, quiz, answer, userAnswer }) {
    const qData = quiz[question];

    const ansBtns = qData.answers.map((ans, idx) => 
        <Answer key={idx} idx={idx} 
            answer={ans} onAnswer={onAnswer} userAnswer={userAnswer} correct={qData.correct} />);

    return <div className="answer-panel">
        {ansBtns}
    </div>;
}

export function Question({ question, onAnswer, quiz, answer, userAnswer }) {
    return <>
        <QuestionPrompt quiz={quiz} question={question} />
        <AnswerPanel quiz={quiz} question={question} onAnswer={onAnswer} userAnswer={userAnswer} />
    </>;
}