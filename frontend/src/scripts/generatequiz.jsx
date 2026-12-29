import { apiQuery } from "../util/apireq";

export default async function generateQuiz(test, questionsCnt) {
    const questions = await apiQuery(`/tests/generate-quiz?id=${test.id}&count=${questionsCnt}`);
    return questions;
}