extends SceneTree
# Headless smoke test: godot --headless --path remaster/godot -s scenes/smoke_test.gd
func _init() -> void:
	var sim := OscSim.new()
	if not sim.start(1, 2, 1, true, 12345):
		print("FAIL start"); quit(1); return
	for i in 600:
		sim.tick(0, 0)
	var s := sim.get_state()
	var a := sim.get_fighter(1)
	var b := sim.get_fighter(2)
	print("state: ", s)
	print("p1: ", a)
	print("p2: ", b)
	quit(0)
