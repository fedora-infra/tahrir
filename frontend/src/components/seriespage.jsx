import { Icon } from "@mdi/react";
import { Button, Card, Row } from "react-bootstrap";
import { useSelector } from "react-redux";
import { Link } from "react-router";

import { useLoadingState } from "../features/hook.js";
import { formatTime, generateIdentity } from "../features/util.js";
import Mistaken from "../routes/mistaken.jsx";
import AccoItem from "./accoitem.jsx";
import SideArea from "./sidearea.jsx";


function BadgeTile({ item }) {
  return (
    <AccoItem
      iden={item.id}
      name={item.name}
      body={item.description}
      foot={formatTime(item.created_on)}
      shot={item.image}
      rare={item.rarity}
    />
  );
}


function SeriesSection({ name, items }) {
  return (
    <div className="ps-2 pe-2 pb-2">
      <div className="d-flex justify-content-between align-items-baseline gap-2">
        <span className="fw-bold text-truncate">{name}</span>
        <span className="small text-secondary text-nowrap">{items.length} badge(s)</span>
      </div>
      <Row className="g-0 pt-1">
        {items.map((item) => (
          <BadgeTile key={generateIdentity(item.id)} item={item} />
        ))}
      </Row>
    </div>
  );
}


export function SeriesBoard({ seriesData }) {
  const vibe = useSelector((data) => data.area.vibe);

  const types = seriesData.types || [];

  return (
    <div className="col-12 col-lg-9 d-flex flex-column gap-2">
      {types.map((btype) => {
        const seriesList = seriesData.series[btype] || [];
        const standalone = seriesData.standalone[btype] || [];
        if (seriesList.length === 0 && standalone.length === 0) {
          return null;
        }
        const count =
          standalone.length + seriesList.reduce((sum, series) => sum + series.badges.length, 0);
        return (
          <Card key={generateIdentity(btype)} className="vibe-border" style={{ "--vibe": vibe }}>
            <Card.Body className="ps-0 pe-0 pt-2 pb-0">
              <Card.Title className="mb-0 ps-2 dataelem" style={{ textTransform: "capitalize" }}>
                {btype}
              </Card.Title>
              <Card.Text className="mb-0 ps-2 small">
                {seriesList.length} series &middot; {count} badge(s)
              </Card.Text>
              <hr className="mt-2 mb-2" />
              {seriesList.map((series) => (
                <SeriesSection
                  key={generateIdentity(series.id)}
                  name={series.name}
                  items={series.badges}
                />
              ))}
              {standalone.length > 0 && <SeriesSection name="Standalone" items={standalone} />}
            </Card.Body>
          </Card>
        );
      })}
    </div>
  );
}


export default function SeriesPage({ query, title, buttons }) {
  const { data: seriesData, isLoading, error } = query;
  const vibe = useSelector((data) => data.area.vibe);

  useLoadingState(isLoading);

  if (error) {
    return <Mistaken />;
  }

  if (isLoading || !seriesData) {
    return null;
  }

  const types = seriesData.types || [];
  const seriesCount = types.reduce((sum, btype) => sum + (seriesData.series[btype] || []).length, 0);
  const badgeCount = types.reduce(
    (sum, btype) =>
      sum +
      (seriesData.standalone[btype] || []).length +
      (seriesData.series[btype] || []).reduce((inner, series) => inner + series.badges.length, 0),
    0
  );

  return (
    <div className="row g-2 mb-2">
      <SideArea>
        <Card className="vibe-border" style={{ "--vibe": vibe }}>
          <Card.Body className="p-2">
            <Card.Title className="dataelem text-truncate">{title}</Card.Title>
            <Card.Text className="small">
              {seriesCount} series &middot; {badgeCount} badge(s)
            </Card.Text>
          </Card.Body>
        </Card>
        {buttons.map(({ to, icon, name }) => (
          <Button
            key={generateIdentity(to)}
            as={Link}
            to={to}
            variant="outline-secondary"
            className="d-grid d-inline-flex align-items-center ps-1 vibe-border"
            size="sm"
            style={{ "--vibe": vibe }}
          >
            <Icon path={icon} size={0.875} className="me-1" />
            {name}
          </Button>
        ))}
      </SideArea>
      <SeriesBoard seriesData={seriesData} />
    </div>
  );
}
