export const FETCH_DASHBOARD_REQUEST = "dashboard/FETCH_REQUEST";
export const FETCH_DASHBOARD_SUCCESS = "dashboard/FETCH_SUCCESS";
export const FETCH_DASHBOARD_FAILURE = "dashboard/FETCH_FAILURE";
export const START_LIVE_REFRESH      = "dashboard/START_LIVE_REFRESH";
export const STOP_LIVE_REFRESH       = "dashboard/STOP_LIVE_REFRESH";
export const ADD_LIVE_EVENT          = "dashboard/ADD_LIVE_EVENT";

export const fetchDashboardRequest = ()         => ({ type: FETCH_DASHBOARD_REQUEST });
export const fetchDashboardSuccess = (data)     => ({ type: FETCH_DASHBOARD_SUCCESS, payload: data });
export const fetchDashboardFailure = (error)    => ({ type: FETCH_DASHBOARD_FAILURE, payload: error });
export const startLiveRefresh      = ()         => ({ type: START_LIVE_REFRESH });
export const stopLiveRefresh       = ()         => ({ type: STOP_LIVE_REFRESH });
export const addLiveEvent          = (event)    => ({ type: ADD_LIVE_EVENT, payload: event });
