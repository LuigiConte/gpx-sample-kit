"""Small application recipes for gpxpy objects; no files, network or mutation."""


def elevation_runs(gpx):
    """Return observed (latitude, longitude, elevation) runs, splitting at every gap.

    Standalone waypoints and routes are excluded. Keep one-point runs as observations;
    plotting libraries may render them as markers rather than lines. Never fill gaps.
    """
    runs = []
    for track in gpx.tracks:
        for segment in track.segments:
            run = []
            for point in segment.points:
                if point.elevation is None:
                    if run:
                        runs.append(run)
                        run = []
                else:
                    run.append((point.latitude, point.longitude, point.elevation))
            if run:
                runs.append(run)
    return runs


def unwrap_segment(points):
    """Return new (longitude, latitude) pairs taking the shortest longitude step.

    Call independently for each segment. This is display preparation, not a distance
    calculation, route recommendation or RFC 7946 antimeridian cutting algorithm.
    """
    result = []
    for point in points:
        longitude = point.longitude
        if result:
            while longitude - result[-1][0] > 180:
                longitude -= 360
            while longitude - result[-1][0] < -180:
                longitude += 360
        result.append((longitude, point.latitude))
    return result
