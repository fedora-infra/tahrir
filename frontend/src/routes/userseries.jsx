import { useSelector } from "react-redux";
import { useParams } from "react-router";

import { SeriesBoard } from "../components/seriespage.jsx";
import SideArea from "../components/sidearea.jsx";
import UserCard from "../components/usercard.jsx";
import UserSide from "../components/userside.jsx";
import { useRetrieveIdentityQuery, useRetrieveUserSeriesQuery } from "../features/call.js";
import { useLoadingState } from "../features/hook.js";
import Mistaken from "./mistaken.jsx";

export default function UserSeries() {
  const { slugdata: identity } = useParams();
  const authUser = useSelector((data) => data.auth.user);

  const {
    data: user,
    isLoading: userLoading,
    error: userError,
  } = useRetrieveIdentityQuery(identity, {
    skip: !identity,
  });

  const {
    data: seriesData,
    isLoading: seriesLoading,
    error: seriesError,
  } = useRetrieveUserSeriesQuery(identity, {
    skip: !identity,
  });

  useLoadingState(userLoading || seriesLoading);

  if (userError || seriesError) {
    return <Mistaken />;
  }

  if (seriesLoading || !seriesData) {
    return null;
  }

  return (
    <div className="row g-2 mb-2">
      <SideArea>
        {user && (
          <UserCard
            mail={user.user.mail}
            name={user.user.nickname}
            rank={user.rank}
            perc={user.percentile}
            poll={user.badges.length}
            earn={user.percent_earned}
          />
        )}
        <UserSide identity={identity} authUser={authUser} />
      </SideArea>
      <SeriesBoard seriesData={seriesData} />
    </div>
  );
}
