import { takeLatest, call, put, delay, all, race, take } from "redux-saga/effects";
import {
  FETCH_DASHBOARD_REQUEST, START_LIVE_REFRESH, STOP_LIVE_REFRESH,
  fetchDashboardSuccess, fetchDashboardFailure
} from "./dashboard.actions";
import { readAgentScore } from "../../utils/algorand";

const SELLER_A = import.meta.env.VITE_SELLER_A_ADDRESS || "";
const SELLER_B = import.meta.env.VITE_SELLER_B_ADDRESS || "";
const INTERVAL = Number(import.meta.env.VITE_REFRESH_INTERVAL_MS || "30000");

function* fetchBothSellers() {
  try {
    const [sellerA, sellerB] = yield all([
      SELLER_A ? call(readAgentScore, SELLER_A) : null,
      SELLER_B ? call(readAgentScore, SELLER_B) : null,
    ]);
    yield put(fetchDashboardSuccess({ sellerA, sellerB }));
  } catch (err) {
    yield put(fetchDashboardFailure(err.message));
  }
}

function* livePollLoop() {
  while (true) {
    yield call(fetchBothSellers);
    const { stop } = yield race({ stop: take(STOP_LIVE_REFRESH), wait: delay(INTERVAL) });
    if (stop) return;
  }
}

export function* dashboardSaga() {
  yield takeLatest(FETCH_DASHBOARD_REQUEST, fetchBothSellers);
  yield takeLatest(START_LIVE_REFRESH, livePollLoop);
}
