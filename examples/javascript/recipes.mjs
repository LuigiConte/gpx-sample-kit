/** Return independent GeoJSON line parts without joining tracks, routes or segments. */
export function lineParts(feature) {
  if (feature.geometry.type === 'LineString') return [feature.geometry.coordinates];
  if (feature.geometry.type === 'MultiLineString') return feature.geometry.coordinates;
  return [];
}

/** Observed elevation runs; 2D coordinates split a run, while a third ordinate of 0 stays. */
export function elevationRuns(feature) {
  const runs = [];
  for (const part of lineParts(feature)) {
    let run = [];
    for (const coordinate of part) {
      if (coordinate.length < 3 || coordinate[2] == null) {
        if (run.length) runs.push(run);
        run = [];
      } else {
        run.push([...coordinate]);
      }
    }
    if (run.length) runs.push(run);
  }
  return runs;
}

/** Display preparation for one line part; does not modify GPX or cut RFC 7946 geometry. */
export function unwrapLine(coordinates) {
  const result = [];
  for (const [longitude, ...rest] of coordinates) {
    let x = longitude;
    if (result.length) {
      while (x - result.at(-1)[0] > 180) x -= 360;
      while (x - result.at(-1)[0] < -180) x += 360;
    }
    result.push([x, ...rest]);
  }
  return result;
}
