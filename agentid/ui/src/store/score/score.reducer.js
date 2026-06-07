import {
  FETCH_SCORE_REQUEST, FETCH_SCORE_SUCCESS, FETCH_SCORE_FAILURE, CLEAR_SCORE
} from "./score.actions";

const initial = { data: null, loading: false, error: null, address: null };

export default function scoreReducer(state = initial, action) {
  switch (action.type) {
    case FETCH_SCORE_REQUEST:
      return { ...state, loading: true, error: null, address: action.payload };
    case FETCH_SCORE_SUCCESS:
      return { ...state, loading: false, data: action.payload, error: null };
    case FETCH_SCORE_FAILURE:
      return { ...state, loading: false, error: action.payload };
    case CLEAR_SCORE:
      return initial;
    default:
      return state;
  }
}
