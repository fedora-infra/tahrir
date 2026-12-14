import { useState } from "react";
import { Button, Card, Form, Image, InputGroup, OverlayTrigger, Popover, Table } from "react-bootstrap";
import { useSelector } from "react-redux";

import {
  useAdditionMilestoneMutation,
  useCreationSeriesMutation,
  useDeletionMilestoneMutation,
  useDeletionSeriesMutation,
  useRetrieveAccoListQuery,
  useRetrieveAdminSeriesQuery,
  useUpdationMilestoneMutation,
  useUpdationSeriesMutation,
} from "../../features/call.js";
import { useLoadingState } from "../../features/hook.js";
import { generateIdentity, relativeImageUrl } from "../../features/util.js";

const TYPES = ["community", "content", "development", "event", "miscellaneous", "quality"];


function SeriesForm({ series, onTask, busy }) {
  const [form, makeForm] = useState({
    name: series?.name || "",
    description: series?.description || "",
    type: series?.type || "miscellaneous",
    id: series?.id || "",
  });

  const handleFormChange = (field, value) => {
    makeForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleTask = (event) => {
    event.preventDefault();
    onTask({ ...form, id: series ? undefined : form.id });
  };

  return (
    <Form onSubmit={handleTask}>
      <Form.Group className="mb-2">
        <Form.Label className="small mb-0">Name</Form.Label>
        <Form.Control
          size="sm"
          value={form.name}
          onChange={(event) => handleFormChange("name", event.target.value)}
          required
        />
      </Form.Group>
      <Form.Group className="mb-2">
        <Form.Label className="small mb-0">Description</Form.Label>
        <Form.Control
          size="sm"
          value={form.description}
          onChange={(event) => handleFormChange("description", event.target.value)}
          required
        />
      </Form.Group>
      <Form.Group className="mb-2">
        <Form.Label className="small mb-0">Type</Form.Label>
        <Form.Select
          size="sm"
          value={form.type}
          onChange={(event) => handleFormChange("type", event.target.value)}
        >
          {TYPES.map((type) => (
            <option key={type} value={type}>
              {type}
            </option>
          ))}
        </Form.Select>
      </Form.Group>
      {!series && (
        <Form.Group className="mb-2">
          <Form.Label className="small mb-0">ID</Form.Label>
          <Form.Control
            size="sm"
            value={form.id}
            onChange={(event) => handleFormChange("id", event.target.value)}
            placeholder="generated from the name if empty"
          />
        </Form.Group>
      )}
      <Button type="submit" variant="primary" size="sm" disabled={busy}>
        {series ? "Save series" : "Create series"}
      </Button>
    </Form>
  );
}


function EntryRow({ seriesId, entry, busy }) {
  const [position, makePosition] = useState(entry.position);
  const [syncedPosition, makeSyncedPosition] = useState(entry.position);
  const [updationMilestone] = useUpdationMilestoneMutation();
  const [deletionMilestone] = useDeletionMilestoneMutation();

  // keep the input in sync when the refetched data changes
  if (entry.position !== syncedPosition) {
    makeSyncedPosition(entry.position);
    makePosition(entry.position);
  }

  const savePosition = () => {
    if (position !== entry.position) {
      updationMilestone({ series_id: seriesId, milestone_id: entry.id, position: position });
    }
  };

  const icon = relativeImageUrl(entry.badge.image);

  return (
    <tr>
      <td style={{ width: "9rem" }}>
        <InputGroup size="sm">
          <Form.Control
            type="number"
            value={position}
            onChange={(event) => makePosition(Number(event.target.value))}
            onBlur={savePosition}
          />
          <Button
            variant="outline-secondary"
            onClick={savePosition}
            disabled={busy || position === entry.position}
          >
            Set
          </Button>
        </InputGroup>
      </td>
      <td style={{ width: "3rem" }}>
        <OverlayTrigger
          placement="right"
          trigger={["hover", "focus"]}
          overlay={
            <Popover id={`series-entry-${entry.id}`} className="bodyelem">
              <Popover.Header className="p-2 fw-bold text-truncate">{entry.badge.name}</Popover.Header>
              <Popover.Body className="p-1">
                <p className="small px-1 mb-1">{entry.badge.description}</p>
                <Image src={icon} width={256} height={256} alt={entry.badge.name} className="d-block mx-auto" />
              </Popover.Body>
            </Popover>
          }
        >
          <Image
            src={icon}
            alt={entry.badge.name}
            height={32}
            style={{ verticalAlign: "middle" }}
            tabIndex={0}
          />
        </OverlayTrigger>
      </td>
      <td>
        {entry.badge.name} <code>{entry.badge.id}</code>
      </td>
      <td style={{ width: "6rem" }}>
        <Button
          size="sm"
          variant="outline-danger"
          onClick={() => deletionMilestone({ series_id: seriesId, milestone_id: entry.id })}
          disabled={busy}
        >
          Remove
        </Button>
      </td>
    </tr>
  );
}


function AddEntry({ seriesId, entries, busy }) {
  const { data: badgesData } = useRetrieveAccoListQuery();
  const [additionMilestone] = useAdditionMilestoneMutation();
  const [badgeId, makeBadgeId] = useState("");
  const suggested = entries.length ? Math.max(...entries.map((e) => e.position || 0)) + 10 : 10;
  const [position, makePosition] = useState(suggested);
  const [syncedSuggested, makeSyncedSuggested] = useState(suggested);

  // keep the suggested position in sync when the entries change
  if (suggested !== syncedSuggested) {
    makeSyncedSuggested(suggested);
    makePosition(suggested);
  }

  const badges = (badgesData?.disordered?.full || []).slice().sort((a, b) =>
    (a.name || "").localeCompare(b.name || "")
  );

  const handleTask = (event) => {
    event.preventDefault();
    if (badgeId) {
      additionMilestone({ series_id: seriesId, badge_id: badgeId, position: position });
    }
  };

  return (
    <Form onSubmit={handleTask} className="d-flex gap-2 flex-wrap align-items-end">
      <Form.Group style={{ minWidth: "20rem", flex: 1 }}>
        <Form.Label className="small mb-0">Badge</Form.Label>
        <Form.Select
          size="sm"
          value={badgeId}
          onChange={(event) => makeBadgeId(event.target.value)}
          required
        >
          <option value="">— choose a badge —</option>
          {badges.map((badge) => (
            <option key={badge.id} value={badge.id}>
              {badge.name} ({badge.id})
            </option>
          ))}
        </Form.Select>
      </Form.Group>
      <Form.Group style={{ width: "7rem" }}>
        <Form.Label className="small mb-0">Position</Form.Label>
        <Form.Control
          size="sm"
          type="number"
          value={position}
          onChange={(event) => makePosition(Number(event.target.value))}
        />
      </Form.Group>
      <Button type="submit" variant="success" size="sm" disabled={busy || !badgeId}>
        Add badge
      </Button>
    </Form>
  );
}


function EditSeries({ series, onBack, busy }) {
  const vibe = useSelector((data) => data.area.vibe);
  const [updationSeries] = useUpdationSeriesMutation();
  const [deletionSeries] = useDeletionSeriesMutation();

  return (
    <Card className="vibe-border" style={{ "--vibe": vibe }}>
      <Card.Body className="p-2">
        <Card.Title className="dataelem">
          {series.name} <code>{series.id}</code>
        </Card.Title>
        <SeriesForm
          series={series}
          busy={busy}
          onTask={(form) => updationSeries({ series_id: series.id, ...form })}
        />
        <hr className="mt-2 mb-2" />
        <Card.Text className="small mb-1">
          {series.entries.length} entries — positions are in steps of ten by default, so a badge
          can be inserted between two existing ones (15 between 10 and 20) without renumbering.
        </Card.Text>
        <Table size="sm" className="mb-2" hover>
          <thead>
            <tr>
              <th style={{ width: "9rem" }}>Position</th>
              <th style={{ width: "3rem" }} />
              <th>Badge</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {series.entries.map((entry) => (
              <EntryRow key={entry.id} seriesId={series.id} entry={entry} busy={busy} />
            ))}
          </tbody>
        </Table>
        <AddEntry seriesId={series.id} entries={series.entries} busy={busy} />
        <hr className="mt-2 mb-2" />
        <div className="d-flex gap-2">
          <Button variant="secondary" size="sm" onClick={onBack}>
            Back to the list
          </Button>
          <Button
            variant="danger"
            size="sm"
            disabled={busy}
            onClick={() => {
              if (window.confirm("Delete this series? The badges themselves are NOT removed.")) {
                deletionSeries(series.id);
                onBack();
              }
            }}
          >
            Delete series
          </Button>
        </div>
      </Card.Body>
    </Card>
  );
}


export default function SeriesEditor({ show }) {
  const vibe = useSelector((data) => data.area.vibe);
  const [selected, makeSelected] = useState(null);
  const [creating, makeCreating] = useState(false);

  const {
    data: seriesList,
    error,
    isLoading,
  } = useRetrieveAdminSeriesQuery(undefined, {
    skip: !show,
  });
  const [creationSeries, { isLoading: creatingBusy }] = useCreationSeriesMutation();

  useLoadingState(isLoading);

  if (!show) return null;

  if (isLoading) {
    return null;
  }

  if (error) {
    return (
      <Card className="vibe-border" style={{ "--vibe": vibe }}>
        <Card.Body className="p-2">
          <Card.Text className="small mb-0">
            The series list could not be loaded ({error?.status}).
          </Card.Text>
        </Card.Body>
      </Card>
    );
  }

  const busy = creatingBusy;
  const selectedSeries = seriesList?.find((series) => series.id === selected);

  if (selectedSeries) {
    return <EditSeries series={selectedSeries} onBack={() => makeSelected(null)} busy={busy} />;
  }

  return (
    <>
      {creating && (
        <Card className="vibe-border mb-2" style={{ "--vibe": vibe }}>
          <Card.Body className="p-2">
            <Card.Title className="dataelem">New series</Card.Title>
            <SeriesForm
              busy={creatingBusy}
              onTask={async (form) => {
                try {
                  const created = await creationSeries(form).unwrap();
                  makeCreating(false);
                  makeSelected(created.id);
                } catch (creationError) {
                  window.alert(creationError?.data?.error || "Creation failed");
                }
              }}
            />
          </Card.Body>
        </Card>
      )}
      <Card className="vibe-border" style={{ "--vibe": vibe }}>
        <Card.Body className="p-2">
          <Card.Title className="dataelem d-flex align-items-center">
            <span className="me-auto">{seriesList?.length || 0} series</span>
            <Button
              variant="outline-secondary"
              size="sm"
              onClick={() => makeCreating((current) => !current)}
            >
              {creating ? "Cancel new series" : "New series"}
            </Button>
          </Card.Title>
          <Table size="sm" hover>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Type</th>
                <th>Entries</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {(seriesList || []).map((series) => (
                <tr key={generateIdentity(series.id)}>
                  <td>
                    <code>{series.id}</code>
                  </td>
                  <td>{series.name}</td>
                  <td>{series.type}</td>
                  <td>{series.entries.length}</td>
                  <td style={{ width: "5rem" }}>
                    <Button size="sm" variant="primary" onClick={() => makeSelected(series.id)}>
                      Edit
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card.Body>
      </Card>
    </>
  );
}
