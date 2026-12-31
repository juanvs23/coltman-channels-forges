/* Reusable multi-instant THREE.Box3 collision guard for HyperFrames 3D inserts.
 * Evaluates bounding-box clearance at multiple timeline samples (not only t=0),
 * catching unintended overlaps introduced by animation before rendering.
 */

export function evaluateBox3Timeline(THREE, scene, pairs, sampleTimes, renderAt) {
  const violations = [];
  const samples = [];

  for (const t of sampleTimes) {
    renderAt(t);
    scene.updateMatrixWorld(true);
    const checks = [];
    for (const pair of pairs) {
      const boxA = new THREE.Box3().setFromObject(pair.a);
      const boxB = new THREE.Box3().setFromObject(pair.b);
      const intersects = boxA.intersectsBox(boxB);
      const gapX = +(boxB.min.x - boxA.max.x).toFixed(4);
      const gap = intersects ? 0 : +Math.max(
        boxA.min.x - boxB.max.x,
        boxB.min.x - boxA.max.x,
        boxA.min.z - boxB.max.z,
        boxB.min.z - boxA.max.z,
        boxA.min.y - boxB.max.y,
        boxB.min.y - boxA.max.y
      ).toFixed(4);
      const expectedCollision = Boolean(pair.allowCollisionAt && pair.allowCollisionAt(t));
      const ok = !intersects || expectedCollision;
      checks.push({ id: pair.id, intersects, gap_m: gap, gap_x_m: gapX, expected: expectedCollision, ok });
      if (!ok) {
        violations.push({ id: pair.id, t, gap_x_m: gapX, reason: "unexpected Box3 overlap" });
      }
    }
    samples.push({ t, checks });
  }

  // Restore rest frame (t=0) cleanly
  renderAt(sampleTimes[0] ?? 0);
  scene.updateMatrixWorld(true);
  return { ok: violations.length === 0, violations, samples };
}
