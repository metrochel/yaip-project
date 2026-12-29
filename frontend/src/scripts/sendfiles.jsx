import { apiQuery } from "../util/apireq";

async function readFile(file) {
    const reader = new FileReader();

    return await new Promise((resolve, reject) => {
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = (e) => reject(e.target.error);

        reader.readAsDataURL(file);
    });
}

export async function uploadMarkdownFile(discipline, file) {
    const fileData = await readFile(file);

    if (!(fileData.startsWith("data:text/markdown"))) {
        const format = fileData.match("data:(*);");
        throw new TypeError(`Ожидался тип данных text/markdown, получен ${format}.`);
    }

    const content = fileData.replace("data:text/markdown;base64,", "");

    const payload = {
        filename: file.name,
        discipline: discipline,
        content: content
    }

    const response = await apiQuery("/factoid/post-file", payload);
    if (!response.created) {
        throw Error(`Не удалось загрузить файл ${file}. Ответ сервера: \n${response}`);
    }

    return response.images;
}

export async function uploadImageFile(file) {
    const fileData = await readFile(file);

    if (!(fileData.startsWith("data:image/"))) {
        const format = fileData.match("data:(*);");
        throw new TypeError(`Ожидался тип данных image/*, получен ${format}.`);
    }

    const content = fileData.replace(RegExp("data:image/(.+?);base64,"), "");
    
    const payload = {
        filename: file.name,
        content: content
    }

    const response = await apiQuery("/assets/post-image", payload);
}