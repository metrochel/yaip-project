import Markdown from "react-markdown";
import '../style/cardstyle.css';
import { useNavigate } from "react-router-dom";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

function MarkdownCard({ children }) {
    return <Markdown
        remarkPlugins={[remarkMath]}
        rehypePlugins={[rehypeKatex]}
        disallowedElements={['a', 'ol', 'ul', 'li']}
        unwrapDisallowed={true}
        >{children}</Markdown>;
}

export function FactoidCard({id, name, content}) {
    const navigate = useNavigate();

    return <div className="factoid-card" key={id}>
        <div className="factoid-title"><MarkdownCard>{name}</MarkdownCard></div>
        <div className="factoid-content"><MarkdownCard>{content}</MarkdownCard></div>
        <button onClick={() => navigate(`/factoid/${id}`)}>Подробнее</button>
    </div>;
}

export function ModuleSection({moduleNo, factoids}) {
    const factoidCards = factoids.map((factoid) =>
        <FactoidCard key={factoid.id} id={factoid.id} name={factoid.name} content={factoid.content} />
    );

    return <>
        <h2>Модуль {moduleNo}</h2>
        <section id="module-tests">
            {factoidCards}
        </section>
    </>;
}