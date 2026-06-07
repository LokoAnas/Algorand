import { all } from "redux-saga/effects";
import { scoreSaga } from "./score/score.saga";
import { dashboardSaga } from "./dashboard/dashboard.saga";

export default function* rootSaga() {
  yield all([scoreSaga(), dashboardSaga()]);
}
