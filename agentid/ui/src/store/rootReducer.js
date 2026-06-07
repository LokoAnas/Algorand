import { combineReducers } from "@reduxjs/toolkit";
import scoreReducer from "./score/score.reducer";
import dashboardReducer from "./dashboard/dashboard.reducer";
import uiReducer from "./ui/ui.reducer";

export default combineReducers({
  score: scoreReducer,
  dashboard: dashboardReducer,
  ui: uiReducer,
});
