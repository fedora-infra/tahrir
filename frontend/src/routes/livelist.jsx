import { mdiAlertCircleOutline, mdiHistory, mdiLayersOutline, mdiViewGridPlus } from "@mdi/js";

import ItemPage from "../components/itempage.jsx";
import { useRetrieveLiveListQuery } from "../features/call.js";

export default function LiveList() {
  return (
    <ItemPage
      query={useRetrieveLiveListQuery()}
      title="Actively functional"
      dataKey="full"
      buttons={[
        { to: "/deadlist", icon: mdiAlertCircleOutline, name: "Formerly functional" },
        { to: "/recently", icon: mdiHistory, name: "Recently introduced" },
        { to: "/assembly", icon: mdiViewGridPlus, name: "Complete collection" },
        { to: "/series", icon: mdiLayersOutline, name: "Complete collection by series" },
      ]}
    />
  );
}
