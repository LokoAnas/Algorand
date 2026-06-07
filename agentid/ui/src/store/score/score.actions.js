export const FETCH_SCORE_REQUEST = "score/FETCH_SCORE_REQUEST";
export const FETCH_SCORE_SUCCESS = "score/FETCH_SCORE_SUCCESS";
export const FETCH_SCORE_FAILURE = "score/FETCH_SCORE_FAILURE";
export const CLEAR_SCORE         = "score/CLEAR_SCORE";

export const fetchScoreRequest = (address) => ({ type: FETCH_SCORE_REQUEST, payload: address });
export const fetchScoreSuccess = (data)    => ({ type: FETCH_SCORE_SUCCESS, payload: data });
export const fetchScoreFailure = (error)   => ({ type: FETCH_SCORE_FAILURE, payload: error });
export const clearScore        = ()        => ({ type: CLEAR_SCORE });
