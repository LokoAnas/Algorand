import { takeLatest, call, put } from "redux-saga/effects";
import { FETCH_SCORE_REQUEST, fetchScoreSuccess, fetchScoreFailure } from "./score.actions";
import { readAgentScore } from "../../utils/algorand";

function* fetchScore(action) {
  try {
    const data = yield call(readAgentScore, action.payload);
    yield put(fetchScoreSuccess(data));
  } catch (err) {
    yield put(fetchScoreFailure(err.message || "Failed to fetch score"));
  }
}

export function* scoreSaga() {
  yield takeLatest(FETCH_SCORE_REQUEST, fetchScore);
}
