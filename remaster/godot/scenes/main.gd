extends Node3D
# Placeholder 3D view of the fight simulation (OscSim). World px -> metres: 1 m = 100 px.
# P1 keys: arrows + Z X C V (the original buttons). P2 is the CPU.
# Pass `-- --demo [--shot=path.png]` to script P1 and (optionally) save a screenshot.

const PX := 0.01
const TICK := 0.028
const COLORS := [Color(0.9, 0.7, 0.2), Color(0.25, 0.5, 0.9)]

var sim := OscSim.new()
var acc := 0.0
var demo := false
var shot_path := ""
var shot_frames := 0
var bodies: Array[Node3D] = []
var models: Array[Node3D] = []
var players: Array[AnimationPlayer] = []
var clip_of: Array[String] = ["", ""]
var boxes: Array[MeshInstance3D] = []
var cam: Camera3D
var hud: Label

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a == "--demo": demo = true
		if a.begins_with("--shot="): shot_path = a.substr(7)
	if not sim.start(1, 2, 1, true, 12345):
		push_error("OscSim.start failed"); return
	_build_world()

func _build_world() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.12, 0.14, 0.2)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.5, 0.55, 0.65)
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -30, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var floor_mi := MeshInstance3D.new()
	var plane := PlaneMesh.new(); plane.size = Vector2(40, 8)
	floor_mi.mesh = plane
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.3, 0.3, 0.33); fm.roughness = 0.9
	floor_mi.material_override = fm
	floor_mi.position = Vector3(8, 0, 0)
	add_child(floor_mi)
	for i in 2:
		var root := Node3D.new()
		var model: Node3D = load("res://models/mannequin.glb").instantiate()
		model.rotation.y = PI / 2.0   # the glb faces +Z; the fight plane faces +X
		root.add_child(model)
		var tint := StandardMaterial3D.new(); tint.albedo_color = COLORS[i]
		for mi in model.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = tint
		var ap: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
		for n in ["idle", "walk"]:
			ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
		models.append(model); players.append(ap)
		add_child(root); bodies.append(root)
		var hb := MeshInstance3D.new()   # attack hitbox
		var bm := BoxMesh.new(); bm.size = Vector3(1, 1, 0.3)
		hb.mesh = bm
		var hm := StandardMaterial3D.new(); hm.albedo_color = Color(1, 0.2, 0.2, 0.5)
		hm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		hb.material_override = hm; hb.visible = false
		add_child(hb); boxes.append(hb)
	cam = Camera3D.new(); cam.fov = 40
	add_child(cam)
	hud = Label.new()
	hud.position = Vector2(16, 12)
	var layer := CanvasLayer.new(); layer.add_child(hud); add_child(layer)

func _input_bits() -> int:
	var b := 0
	if Input.is_key_pressed(KEY_UP): b |= 1
	if Input.is_key_pressed(KEY_DOWN): b |= 2
	if Input.is_key_pressed(KEY_LEFT): b |= 4
	if Input.is_key_pressed(KEY_RIGHT): b |= 8
	if Input.is_key_pressed(KEY_Z): b |= 16
	if Input.is_key_pressed(KEY_X): b |= 32
	if Input.is_key_pressed(KEY_C): b |= 64
	if Input.is_key_pressed(KEY_V): b |= 128
	return b

func _demo_bits(t: int) -> int:
	# walk right for a while, then punch every so often
	if t < 60: return 8
	return 16 if (t / 8) % 3 == 0 else 0

var ticks := 0
func _process(delta: float) -> void:
	acc += delta
	if demo: acc = max(acc, TICK)   # one tick per frame, deterministic
	while acc >= TICK:
		acc -= TICK
		sim.tick(_demo_bits(ticks) if demo else _input_bits(), 0)
		ticks += 1
	_sync_view()
	if shot_path != "":
		shot_frames += 1
		if shot_frames == 160:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(shot_path)
			get_tree().quit()

func _to_world(f: Dictionary) -> Vector3:
	return Vector3(f["x"] * PX, (300.0 - f["y"]) * PX, 0)

func _sync_view() -> void:
	var xs := []
	for i in 2:
		var f := sim.get_fighter(i + 1)
		var p := _to_world(f)
		bodies[i].position = p
		bodies[i].rotation.y = 0.0 if f["facing"] == 1 else PI
		var clip := _clip_for(f)
		if clip != clip_of[i]:
			clip_of[i] = clip
			players[i].play(clip, 0.08)
		var hb: Rect2i = f["hit_box"]
		boxes[i].visible = f["attacking"] and hb.size.x > 0
		if boxes[i].visible:
			var dir := 1.0 if f["facing"] == 1 else -1.0
			boxes[i].scale = Vector3(hb.size.x * PX, hb.size.y * PX, 1)
			boxes[i].position = Vector3((f["x"] + dir * (hb.position.x + hb.size.x * 0.5)) * PX,
				(300.0 - f["y"] - (hb.position.y + hb.size.y * 0.5)) * PX + 0.0, 0)
		xs.append(p.x)
	var mid: float = (xs[0] + xs[1]) * 0.5
	var spread: float = abs(xs[0] - xs[1])
	var dist: float = max(6.5, spread * 1.3 + 4.5)
	cam.position = Vector3(mid, 1.3, dist)
	cam.look_at(Vector3(mid, 1.0, 0))
	_sync_effects()
	var s := sim.get_state()
	var a := sim.get_fighter(1); var b := sim.get_fighter(2)
	hud.text = "P1 %d   |   %d   |   P2 %d      round %d   tick %d" % [a["health"], s["timer"], b["health"], s["round"], s["tick"]]

# Sim state -> clip (docs/spec/05-fight-engine.md, state table).
func _clip_for(f: Dictionary) -> String:
	var st := int(f["state"])
	match st:
		1: return "idle"
		2: return "walk"
		3, 5: return "punch"          # stand LP / HP
		4, 6: return "kick"           # stand LK / HK
		7: return "crouch"
		8, 10: return "crouch_punch"
		9, 11: return "crouch_kick"
		12: return "jump"
		13, 15: return "jump_punch"
		14, 16: return "jump_kick"
		17, 18: return "hit"
		19, 20: return "down"
		21, 22: return "block"
		23: return "taunt"
		24: return "punch"            # throw (placeholder)
	if st >= 25:
		return "special"             # per-character specials and supers share one clip for now
	return "idle"

# Effect slots (projectiles, sparks, debris) drawn as small glowing spheres.
var fx_nodes: Array[MeshInstance3D] = []
func _sync_effects() -> void:
	var fx: Array = sim.get_effects()
	while fx_nodes.size() < fx.size():
		var m := MeshInstance3D.new()
		var sph := SphereMesh.new(); sph.radius = 0.12; sph.height = 0.24
		m.mesh = sph
		var mat := StandardMaterial3D.new(); mat.emission_enabled = true
		mat.emission = Color(1, 0.8, 0.3); mat.albedo_color = Color(1, 0.8, 0.3)
		m.material_override = mat
		add_child(m); fx_nodes.append(m)
	for i in fx_nodes.size():
		fx_nodes[i].visible = i < fx.size()
		if i < fx.size():
			var e: Dictionary = fx[i]
			fx_nodes[i].position = Vector3(e["x"] * PX, (300.0 - e["y"]) * PX + 0.6, 0.0)
