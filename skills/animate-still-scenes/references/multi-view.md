# Multi-view actors

Use the same recognizable individual, lighting, camera height and focal length per view. A labeled contact sheet or a turned 3D model makes comparison easier. Request front, front-right, right profile, rear-right, rear, rear-left, left profile and front-left in that order. For animals with translucent fins or wings, use a controlled background and preserve partial alpha. Check them over light and dark scene patches.

Place each cutout on an equal-sized transparent canvas and register the body pivot, around the thorax on a bee or the middle of the body on a fish. Keep absolute scale across views and leave the natural narrower silhouette when the actor points toward the camera. Avoid normalizing each bounding box to the full canvas. Save each angle as a separate image. Use more angles around prominent turns if the viewpoint changes abruptly. Only the angle reference changes with heading. Build a separate pose cycle or replace the lookup with a render from a 3D model if readable articulation is essential.

Author the route in camera-space units, including an in-depth segment and a crossing behind a foreground occluder. Check the object clears the foreground on the way into view and that its pivot stays fixed as the angle swaps. Evaluate at playback size. Use the same route and depth map with new view assets for another actor.

The [bee example](../examples/bee/scene.json) uses eight generated views of one bee. The registered cutouts demonstrate azimuth and depth on a route. Its fine wings are captured in a single pose.
