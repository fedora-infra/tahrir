import { mdiAlertCircleOutline, mdiCheckCircleOutline, mdiHistory, mdiViewGridPlus } from "@mdi/js";

import SeriesPage from "../components/seriespage.jsx";
import { useRetrieveSeriesListQuery } from "../features/call.js";

export default function SeriesList() {
  return (
    <SeriesPage
      query={useRetrieveSeriesListQuery()}
      title="Complete collection by series"
      buttons={[
        { to: "/assembly", icon: mdiViewGridPlus, name: "Complete collection" },
        { to: "/recently", icon: mdiHistory, name: "Recently introduced" },
        { to: "/livelist", icon: mdiCheckCircleOutline, name: "Actively functional" },
        { to: "/deadlist", icon: mdiAlertCircleOutline, name: "Formerly functional" },
      ]}
    />
  );
}
