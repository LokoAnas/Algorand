import {
  FETCH_DASHBOARD_REQUEST, FETCH_DASHBOARD_SUCCESS, FETCH_DASHBOARD_FAILURE, ADD_LIVE_EVENT
} from "./dashboard.actions";

const initial = {
  sellerA: null, sellerB: null,
  loading: false, error: null, lastUpdated: null,
  liveEvents: [],
};

export default function dashboardReducer(state = initial, action) {
  switch (action.type) {
    case FETCH_DASHBOARD_REQUEST:
      return { ...state, loading: true, error: null };
    case FETCH_DASHBOARD_SUCCESS:
      return {
        ...state, loading: false,
        sellerA: action.payload.sellerA,
        sellerB: action.payload.sellerB,
        lastUpdated: Date.now(),
      };
    case FETCH_DASHBOARD_FAILURE:
      return { ...state, loading: false, error: action.payload };
    case ADD_LIVE_EVENT:
      return {
        ...state,
        liveEvents: [action.payload, ...state.liveEvents].slice(0, 50),
      };
    default:
      return state;
  }
}
