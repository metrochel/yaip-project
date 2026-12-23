import { apiQuery } from "../util/apireq";

async function readFile(file) {
    const reader = new FileReader();

    return await new Promise((resolve, reject) => {
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = (e) => reject(e.target.error);

        reader.readAsDataURL(file);
    });
}

async function uploadMarkdownFile(file, imgFiles) {
    const fileData = await readFile(file);

    if (!(fileData.startsWith("data:text/markdown"))) {
        const format = fileData.match("data:(*);");
        throw new TypeError(`Ожидался тип данных text/markdown, получен ${format}.`);
    }

    const content = fileData.replace("data:text/markdown;base64,", "");

    const payload = {
        filename: file.name,
        content: content
    }

    const response = await apiQuery("/factoid/post-file", payload)
}

export default async function uploadFiles(mdFiles, imgFiles) {
    // for (const file of mdFiles) {
    //     await uploadMarkdownFile(file, imgFiles);
    // }
    uploadMarkdownFile(mdFiles[0]);
}