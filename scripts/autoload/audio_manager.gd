extends Node
## Звуковая система. Все звуки — процедурно сгенерированные WAV-файлы из папки audio/
## (подробности в CREDITS). Кнопка звука в игре управляет общим выключателем.

const SFX_NAMES: Array[String] = [
	"click", "pop", "roll", "plop", "pinch", "bell", "star", "coin", "success", "fail",
	"levelup", "whoosh", "chop", "meow", "purr", "pour_done", "sizzle", "scoop",
	"crack", "grind", "sparkle", "splash", "knead", "stir"
]
const LOOP_NAMES: Array[String] = ["boil_loop", "pour_loop", "rub_loop"]
const MUSIC_NAME := "music_hall"
const POOL_SIZE := 12

var _streams: Dictionary = {}
var _pool: Array[AudioStreamPlayer] = []
var _loops: Dictionary = {}
var _music_player: AudioStreamPlayer
var _next_pool_index := 0
var enabled := true


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	enabled = GameState.sound_on
	for i in range(POOL_SIZE):
		var p := AudioStreamPlayer.new()
		p.name = "Sfx%d" % i
		add_child(p)
		_pool.append(p)
	for loop_name in LOOP_NAMES:
		var lp := AudioStreamPlayer.new()
		lp.name = "Loop_" + loop_name
		add_child(lp)
		var st = _load_stream(loop_name, true)
		if st != null:
			lp.stream = st
			lp.volume_db = -8.0
		_loops[loop_name] = lp
	_music_player = AudioStreamPlayer.new()
	_music_player.name = "Music"
	add_child(_music_player)
	var music = _load_stream(MUSIC_NAME, true)
	if music != null:
		_music_player.stream = music
		_music_player.volume_db = -15.0
	GameState.state_changed.connect(_on_state_changed)


func _on_state_changed() -> void:
	if enabled != GameState.sound_on:
		set_enabled(GameState.sound_on)


func set_enabled(value: bool) -> void:
	enabled = value
	var master_idx := AudioServer.get_bus_index("Master")
	if master_idx >= 0:
		AudioServer.set_bus_mute(master_idx, not enabled)
	if not enabled:
		for lp in _loops.values():
			lp.stop()
		if _music_player != null:
			_music_player.stop()
	else:
		ensure_music()


func _load_stream(sound_name: String, looping: bool = false) -> AudioStream:
	var key := sound_name + ("_loop" if looping else "")
	if _streams.has(key):
		return _streams[key]
	var path := "res://audio/%s.wav" % sound_name
	if not ResourceLoader.exists(path):
		_streams[key] = null
		return null
	var st = load(path)
	if st is AudioStreamWAV:
		var wav: AudioStreamWAV = st.duplicate()
		if looping:
			wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
			wav.loop_begin = 0
			wav.loop_end = int(wav.get_length() * float(wav.mix_rate))
		_streams[key] = wav
		return wav
	_streams[key] = st
	return st


## Проиграть короткий звук. Если файла нет — тихо ничего не делаем.
func play_sfx(sound_name: String, volume_db: float = 0.0, pitch: float = 1.0) -> void:
	if not enabled:
		return
	var st := _load_stream(sound_name, false)
	if st == null:
		return
	var player: AudioStreamPlayer = null
	for i in range(_pool.size()):
		var idx := (_next_pool_index + i) % _pool.size()
		if not _pool[idx].playing:
			player = _pool[idx]
			_next_pool_index = (idx + 1) % _pool.size()
			break
	if player == null:
		player = _pool[_next_pool_index]
		_next_pool_index = (_next_pool_index + 1) % _pool.size()
	player.stream = st
	player.volume_db = volume_db
	player.pitch_scale = clampf(pitch, 0.3, 3.0)
	player.play()


func start_loop(sound_name: String, volume_db: float = -8.0) -> void:
	if not enabled:
		return
	var lp: AudioStreamPlayer = _loops.get(sound_name, null)
	if lp == null or lp.stream == null:
		return
	lp.volume_db = volume_db
	if not lp.playing:
		lp.play()


func stop_loop(sound_name: String) -> void:
	var lp: AudioStreamPlayer = _loops.get(sound_name, null)
	if lp != null and lp.playing:
		lp.stop()


func stop_all_loops() -> void:
	for lp in _loops.values():
		lp.stop()


func ensure_music() -> void:
	if not enabled or _music_player == null or _music_player.stream == null:
		return
	_music_player.volume_db = -15.0
	if not _music_player.playing:
		_music_player.play()


func stop_music() -> void:
	if _music_player != null:
		_music_player.stop()
