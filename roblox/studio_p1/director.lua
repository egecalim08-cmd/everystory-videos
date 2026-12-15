-- EveryStory "In This Town — The Studio" Part 1: shot sequencer (client side)
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local RS = game:GetService("ReplicatedStorage")

local TS = 0.5            -- everything runs at half speed; the edit speeds it back up 2x
local cam = workspace.CurrentCamera
local plr = Players.LocalPlayer
local gui = Instance.new("ScreenGui"); gui.IgnoreGuiInset = true; gui.ResetOnSpawn = false; gui.DisplayOrder = 100
local cover = Instance.new("Frame"); cover.Size = UDim2.fromScale(1, 1); cover.BorderSizePixel = 0
cover.BackgroundColor3 = Color3.new(0, 0, 0); cover.BackgroundTransparency = 0; cover.Parent = gui
gui.Parent = plr:WaitForChild("PlayerGui")
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)

local function clamp(x, a, b) return math.max(a, math.min(b, x)) end
local function lerp(a, b, u) return a + (b - a) * u end
local function ease(u) u = clamp(u, 0, 1); return u * u * (3 - 2 * u) end
local function prog(t, a, b) return clamp((t - a) / (b - a), 0, 1) end
local V = Vector3.new

-- ---------------------------------------------------------------- characters
local ANIM = {
  idle = "rbxassetid://507766388", walk = "rbxassetid://913402848", run = "rbxassetid://913376220",
  point = "rbxassetid://507770453", cheer = "rbxassetid://507770677",
}
local chars = {}
local cast = RS:WaitForChild("Cast")
local function jointAtt(m, name)
  for _, j in ipairs(m:GetDescendants()) do
    if (j:IsA("AnimationConstraint") or j:IsA("Motor6D")) and j.Name == name then
      if j:IsA("AnimationConstraint") then return j.Attachment1, j.Attachment1 and j.Attachment1.CFrame end
      return j, j.C0
    end
  end
end
local function setupChar(name)
  local src = cast:WaitForChild(name, 10)
  if not src then warn("missing " .. name); return nil end
  local m = src:Clone()
  pcall(function() game:GetService("ContentProvider"):PreloadAsync({m}) end)
  local hum = m:FindFirstChildOfClass("Humanoid")
  local hrp = m:FindFirstChild("HumanoidRootPart")
  hrp.Anchored = true
  for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.CanCollide = false end end
  local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
  m.Parent = workspace
  local tracks = {}
  for k, id in pairs(ANIM) do
    local a = Instance.new("Animation"); a.AnimationId = id
    local ok, tr = pcall(function() return animator:LoadAnimation(a) end)
    if ok then tracks[k] = tr end
  end
  local lowest = math.huge
  for _, p in ipairs(m:GetDescendants()) do
    if p:IsA("BasePart") and p ~= hrp then
      local y = p.Position.Y - p.Size.Y / 2
      if y < lowest then lowest = y end
    end
  end
  local footOff = hrp.Position.Y - lowest
  local neck, neckC0 = jointAtt(m, "Neck")
  local rsh, rshC0 = jointAtt(m, "RightShoulder")
  local head = m:FindFirstChild("Head")
  local fc = head and head:FindFirstChildOfClass("FaceControls")
  local c = {m = m, hum = hum, hrp = hrp, tracks = tracks, foot = footOff, neck = neck, neckC0 = neckC0,
             rsh = rsh, rshC0 = rshC0, fc = fc, cur = nil, face = {}, look = {0, 0}, arm = 0}
  chars[name] = c
  return c
end

local function play(c, name, speed)
  if not c then return end
  if c.cur ~= name then
    for k, tr in pairs(c.tracks) do if k ~= name and tr.IsPlaying then tr:Stop(0.25) end end
    local tr = c.tracks[name]
    if tr then tr:Play(0.25); tr.Looped = true end
    c.cur = name
  end
  local tr = c.tracks[name]
  if tr then tr:AdjustSpeed((speed or 1) * TS) end
end

local function place(c, pos, yaw, groundY)
  if not c then return end
  c.hrp.CFrame = CFrame.new(pos.X, groundY + c.foot, pos.Z) * CFrame.Angles(0, yaw + math.pi, 0)
end

local function hide(c) if c then c.hrp.CFrame = CFrame.new(0, -200, 0) end end

-- facial presets (FaceControls property names; missing ones are ignored)
local FACES = {
  neutral = {},
  suspicious = {LeftBrowLowerer = 0.6, RightBrowLowerer = 0.6, LeftEyeSquint = 0.35, RightEyeSquint = 0.35, EyesLookUp = 0.4},
  shocked = {JawDrop = 0.75, LeftBrowRaiser = 1, RightBrowRaiser = 1, LeftUpperLidRaiser = 1, RightUpperLidRaiser = 1, Funneler = 0.4},
  confused = {LeftBrowRaiser = 0.9, RightBrowLowerer = 0.6, LeftLipStretcher = 0.4, JawDrop = 0.15, MouthLeft = 0.4},
  awe = {JawDrop = 0.45, LeftBrowRaiser = 0.8, RightBrowRaiser = 0.8, LeftUpperLidRaiser = 0.6, RightUpperLidRaiser = 0.6, EyesLookUp = 0.3},
  scared = {JawDrop = 0.35, LeftBrowRaiser = 1, RightBrowRaiser = 1, LeftInnerBrowRaiser = 1, RightInnerBrowRaiser = 1,
            LeftUpperLidRaiser = 1, RightUpperLidRaiser = 1, LeftLipStretcher = 0.7, RightLipStretcher = 0.7},
  effort = {LeftEyeSquint = 0.6, RightEyeSquint = 0.6, LeftCheekRaiser = 0.5, RightCheekRaiser = 0.5, JawDrop = 0.3, LeftBrowLowerer = 0.5, RightBrowLowerer = 0.5},
  smirk = {LeftLipCornerPuller = 0.8, LeftBrowLowerer = 0.4, RightBrowLowerer = 0.4, LeftEyeSquint = 0.4, RightEyeSquint = 0.4},
}
local FACE_KEYS = {}
for _, f in pairs(FACES) do for k in pairs(f) do FACE_KEYS[k] = true end end
local function setFace(c, name) if c then c.face = FACES[name] or {} end end

-- ---------------------------------------------------------------- world pieces
local sky = workspace:WaitForChild("SkyBox")
local props = workspace:WaitForChild("Props")
local fl = props:WaitForChild("FallingLight")
local clap = props:WaitForChild("Clapper")
local huss = workspace:WaitForChild("Sets"):WaitForChild("HussSet")
local ball = huss:WaitForChild("Basketball")
local partyWins = huss:WaitForChild("PartyWindows")
local partyLight = huss:FindFirstChild("PartyLight", true)

local panels = {}
for _, m in ipairs(sky:GetChildren()) do
  local w, col, row = m:GetAttribute("wall"), m:GetAttribute("col"), m:GetAttribute("row")
  local falls = false
  if w == "E" and col >= 3 and col <= 5 then falls = true end
  if w == "C" and col >= 7 and row >= 1 and row <= 4 then falls = true end
  if falls then
    local rng = Random.new(col * 31 + row * 7 + (w == "C" and 100 or 0))
    table.insert(panels, {m = m, cf0 = m:GetPivot(), wall = w, col = col, row = row,
      delay = (w == "E" and (5 - row) * 0.28 + math.abs(col - 4) * 0.35 or 0.6 + (col - 7) * 0.3 + rng:NextNumber(0, 0.6)),
      spin = rng:NextNumber(-1, 1), drift = rng:NextNumber(-6, 6)})
  end
end
-- panel physics, deterministic in t (seconds since the collapse started)
local function panelAt(p, t)
  local tt = t - p.delay
  if tt <= 0 then return p.cf0 end
  local g = 70
  local pos0 = p.cf0.Position
  local fallT = math.sqrt(2 * math.max(pos0.Y - 2, 0) / g)
  local u = math.min(tt, fallT)
  local y = pos0.Y - 0.5 * g * u * u
  local inward = (p.wall == "E") and V(-1, 0, 0) or V(0, 0, 0)
  local pos = V(pos0.X, y, pos0.Z) + inward * (8 + p.row * 3) * (u / math.max(fallT, 0.01)) + V(0, 0, p.drift * (u / math.max(fallT, 0.01)))
  local rot = CFrame.Angles(p.spin * 1.6 * u, p.spin * 0.8 * u, 0)
  if tt >= fallT then
    -- lying flat on the ground
    local flat = CFrame.new(pos.X, 1.9 + (p.row or 0) * 0.08, pos.Z) * CFrame.Angles(math.pi / 2, p.spin * 1.2, 0)
    return flat
  end
  return CFrame.new(pos) * (p.cf0 - p.cf0.Position) * rot
end
local function setPanels(t)
  for _, p in ipairs(panels) do p.m:PivotTo(panelAt(p, t)) end
end

local function partyPulse(t)
  local cols = {Color3.fromRGB(255,60,200), Color3.fromRGB(60,220,255), Color3.fromRGB(255,220,60), Color3.fromRGB(140,90,255)}
  local k = math.floor(t * 3)
  for i, w in ipairs(partyWins:GetChildren()) do w.Color = cols[(i + k) % 4 + 1] end
  if partyLight then partyLight.Color = cols[k % 4 + 1] end
end

local function dayLight()
  Lighting.Brightness = 2.2; Lighting.ClockTime = 14
  Lighting.Ambient = Color3.fromRGB(110,110,120); Lighting.OutdoorAmbient = Color3.fromRGB(150,150,160)
  Lighting.ExposureCompensation = 0
end
local function studioLight()
  Lighting.Brightness = 0.6; Lighting.ClockTime = 14
  Lighting.Ambient = Color3.fromRGB(45,45,60); Lighting.OutdoorAmbient = Color3.fromRGB(55,55,75)
  Lighting.ExposureCompensation = 0.2
end

local function shake(cf, amt, t)
  return cf * CFrame.new(math.noise(t * 9, 0.3) * amt, math.noise(0.7, t * 9) * amt, 0) * CFrame.Angles(0, 0, math.noise(t * 7, 5.1) * amt * 0.03)
end
local function camLook(pos, at, fov)
  cam.CFrame = CFrame.lookAt(pos, at); cam.FieldOfView = fov or 50
end

-- ---------------------------------------------------------------- shots
local H, B, D -- hero, baller, director
local ROAD, WALK = 1.2, 1.6 -- road top / sidewalk top
local SHOTS = {}

-- A: normal day, hero walks toward camera; something feels off
SHOTS.A = {dur = 4.2, setup = function() dayLight(); setPanels(0); hide(D); hide(B) end, run = function(t)
  local x = lerp(22, 8, t / 4.2)
  local stop = t > 3.0
  if not stop then play(H, "walk", 0.55) else play(H, "idle", 1) end
  local xx = stop and lerp(22, 8, 3.0 / 4.2) or x
  place(H, V(xx, 0, -4), -math.pi / 2, ROAD)
  setFace(H, t > 2.4 and "suspicious" or "neutral")
  H.look = {t > 2.6 and 0.25 or 0, t > 2.4 and 0.35 * ease(prog(t, 2.4, 3.2)) or 0}
  local cx = lerp(-2, 1, t / 4.2)
  camLook(V(cx, 4.2, -2.5), V(xx, 5.2, -4.2), 48)
end}

-- B: a stage light falls from the sky and smashes on the road
local FL_LAND = V(15, 0, 1.5)
local function lightAt(t) -- t from drop
  local y0 = 105
  local g = 90
  local fallT = math.sqrt(2 * (y0 - 3) / g)
  if t < fallT then
    local y = y0 - 0.5 * g * t * t
    return CFrame.new(FL_LAND.X + 2, y, FL_LAND.Z) * CFrame.Angles(t * 3, t * 2, 0.4), false
  end
  local tt = t - fallT
  local bounce = math.max(0, math.sin(math.min(tt, 0.35) / 0.35 * math.pi)) * 1.2 * math.exp(-tt * 3)
  return CFrame.new(FL_LAND.X, ROAD + 1.7 + bounce, FL_LAND.Z) * CFrame.Angles(0, 0.6, 0.35), true
end
SHOTS.B = {dur = 4.8, setup = function() dayLight(); setPanels(0); hide(D); hide(B) end, run = function(t)
  local drop = 1.0
  local cf, landed = lightAt(math.max(0, t - drop))
  if t < drop then fl:PivotTo(CFrame.new(0, -60, 0)) else fl:PivotTo(cf) end
  local landT = drop + math.sqrt(2 * (105 - 3) / 90)
  local hx = 8
  if t > landT then
    local u = ease(prog(t, landT, landT + 0.4))
    hx = lerp(8, 5.5, u)
    play(H, "idle", 1); setFace(H, "shocked")
    H.look = {0.1, -0.25}
  else
    play(H, "idle", 1); setFace(H, t > 1.6 and "suspicious" or "neutral")
    H.look = {0, t > 1.2 and 0.5 or 0.2}
  end
  place(H, V(hx, 0, -2.5), -math.pi / 2 + 0.5, ROAD)
  local base = CFrame.lookAt(V(-6, 5, 12), V(10, 6.5, -1))
  if t > landT then base = shake(base, 0.9 * math.exp(-(t - landT) * 2.5), t) end
  cam.CFrame = base; cam.FieldOfView = 52
end}

-- C: close-up of the fallen light (it is a studio lamp)
SHOTS.C = {dur = 3.0, setup = function() dayLight(); setPanels(0); hide(D); hide(B)
  local cf = lightAt(10); fl:PivotTo(cf) end, run = function(t)
  play(H, "idle", 1); setFace(H, "confused"); H.look = {0, -0.45}
  place(H, V(5.5, 0, -2.5), -math.pi / 2 + 0.5, ROAD)
  local u = ease(t / 3.0)
  camLook(V(lerp(9.5, 11, u), lerp(3.2, 2.9, u), lerp(7.5, 5.8, u)), V(15, 2.6, 1.5), 40)
end}

-- D: the sky starts falling apart (east end of the street)
SHOTS.D = {dur = 4.4, setup = function() dayLight(); setPanels(0); hide(D); hide(B); fl:PivotTo(lightAt(10)) end, run = function(t)
  setPanels(math.max(0, t - 0.4))
  play(H, "idle", 1); setFace(H, t > 0.8 and "shocked" or "awe"); H.look = {0, 0.55}
  place(H, V(28, 0, -2), -math.pi / 2, ROAD)
  local u = ease(t / 4.4)
  local base = CFrame.lookAt(V(lerp(18, 16, u), 2.6, lerp(3, 4, u)), V(120, lerp(40, 50, u), 0))
  base = shake(base, 0.25, t)
  cam.CFrame = base; cam.FieldOfView = 62
end}

-- E: reveal — behind the sky: trusses, lights, cameras
SHOTS.E = {dur = 4.8, setup = function() dayLight(); setPanels(30); hide(D); hide(B); fl:PivotTo(lightAt(10)) end, run = function(t)
  play(H, "idle", 1); setFace(H, "awe"); H.look = {0, 0.2}
  place(H, V(60, 0, -1), -math.pi / 2, ROAD)
  local u = ease(t / 4.8)
  camLook(V(lerp(44, 54, u), lerp(6, 7, u), lerp(5, 3, u)), V(140, lerp(30, 22, u), 0), 55)
end}

-- F: hero looks around, confused
SHOTS.F = {dur = 3.2, setup = function() dayLight(); setPanels(30); hide(D); hide(B); fl:PivotTo(lightAt(10)) end, run = function(t)
  play(H, "idle", 1); setFace(H, t < 1.6 and "confused" or "scared")
  H.look = {math.sin(t * 2.2) * 0.6, 0.15}
  place(H, V(60, 0, -1), -math.pi / 2, ROAD)
  camLook(V(54.2, 5.6, -1.2 + t * 0.1), V(60, 5.4, -1), 38)
end}

-- G: a clapperboard on the road — it was all a script
SHOTS.G = {dur = 4.4, setup = function() dayLight(); setPanels(30); hide(D); hide(B); fl:PivotTo(lightAt(10))
  clap:PivotTo(CFrame.new(56.5, ROAD + 0.2, 1.2) * CFrame.Angles(0, 0.4, 0)) end, run = function(t)
  play(H, "idle", 1); setFace(H, "shocked"); H.look = {0, -0.55}
  place(H, V(60, 0, -1), -math.pi / 2 - 0.4, ROAD)
  local u = ease(t / 4.4)
  local at = V(56.5, lerp(1.6, 4.5, u), lerp(1.2, 0, u))
  camLook(V(lerp(55, 50, u), lerp(9, 6.5, u), lerp(4, 6, u)), at, 45)
end}

-- H: he walks toward the hole into the studio
SHOTS.H = {dur = 3.2, setup = function() dayLight(); setPanels(30); hide(D); hide(B); fl:PivotTo(lightAt(10)); clap:PivotTo(CFrame.new(0,-60,10)) end, run = function(t)
  local x = lerp(96, 112, t / 3.2)
  play(H, "walk", 0.55); setFace(H, "awe"); H.look = {0, 0.1}
  place(H, V(x, 0, 0), -math.pi / 2, ROAD + 0.4)
  camLook(V(x - 11, 6.5, 3.5), V(x + 25, 9, 0), 55)
end}

-- I: inside, other towns / other studios
SHOTS.I = {dur = 4.4, setup = function() studioLight(); setPanels(30); hide(D); hide(B) end, run = function(t)
  local x = lerp(152, 166, t / 4.4)
  play(H, "walk", 0.5); setFace(H, "awe"); H.look = {math.sin(t * 1.3) * 0.5, 0.1}
  place(H, V(x, 0, 0), -math.pi / 2, 0)
  local u = ease(t / 4.4)
  camLook(V(lerp(186, 190, u), 9, lerp(5, 3, u)), V(x, 5, 0), 58)
end}

-- J: the "huss huss huss" set
local function baller(t)
  local per = 0.62                          -- one dribble
  local ph = (t % per) / per
  local up = math.abs(math.cos(ph * math.pi)) -- 1 at hand, 0 at floor
  local bpos = V(246.2, lerp(1.5, 4.2, up), -34.5)
  ball.CFrame = CFrame.new(bpos) * CFrame.Angles(t * 4, 0, 0)
  B.arm = lerp(-0.6, -0.15, up)
  play(B, "idle", 1); setFace(B, "effort")
  B.look = {0.15, -0.25 + 0.08 * math.sin(t * 10)}
  place(B, V(245, 0, -36), 0.15, 0.7 + math.abs(math.sin(t * math.pi / per)) * 0.0)
  partyPulse(t)
end
SHOTS.J = {dur = 6.0, setup = function() studioLight(); setPanels(30); hide(D) end, run = function(t)
  baller(t)
  play(H, "idle", 1); setFace(H, "confused"); H.look = {0, 0}
  place(H, V(236, 0, -6), math.pi, 0)
  local u = ease(t / 6.0)
  camLook(V(lerp(231, 233, u), 6.5, lerp(4, 1, u)), V(245, 5, -38), 50)
end}

-- K: a voice behind him: "You weren't supposed to find out."
SHOTS.K = {dur = 5.6, setup = function() studioLight(); setPanels(30) end, run = function(t)
  baller(t + 6)
  play(H, "idle", 1)
  local turn = ease(prog(t, 2.2, 3.0))
  setFace(H, t < 2.0 and "confused" or "scared")
  H.look = {turn * 0.9, 0}
  place(H, V(236, 0, -6), math.pi, 0)
  -- director emerges from the dark behind him
  local dz = lerp(16, 2.5, ease(prog(t, 0.3, 2.6)))
  play(D, "idle", 1); setFace(D, "smirk"); D.look = {0, -0.15}
  place(D, V(237.5, 0, -6 + dz), math.pi, 0)
  for _, p in ipairs(D.m:GetDescendants()) do
    if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" then p.LocalTransparencyModifier = 1 - ease(prog(t, 0.2, 1.6)) end
  end
  local u = ease(t / 5.6)
  camLook(V(lerp(235, 235.6, u), 5.6, lerp(-17, -14.5, u)), V(236.4, 5.2, -4), 42)
end}

-- L: close on the director in the dark, red tally light
SHOTS.L = {dur = 2.8, setup = function() studioLight(); setPanels(30) end, run = function(t)
  baller(t + 12)
  play(H, "idle", 1); setFace(H, "scared"); H.look = {0.9, 0}
  place(H, V(236, 0, -6), math.pi, 0)
  play(D, "idle", 1); setFace(D, "smirk"); D.look = {0, -0.1}
  place(D, V(237.5, 0, -3.5), math.pi, 0)
  for _, p in ipairs(D.m:GetDescendants()) do if p:IsA("BasePart") then p.LocalTransparencyModifier = 0 end end
  local u = ease(t / 2.8)
  local hp = D.m.Head.Position
  camLook(hp + V(lerp(1.5, 0.8, u), 0.2, lerp(-9, -6, u)), hp + V(0, -0.2, 0), 35)
end}

-- ---------------------------------------------------------------- per-frame character post (faces, look, dribble arm)
local function postChar(c)
  if not c then return end
  local function setJ(j, base, cf)
    if not j or not base then return end
    if j:IsA("Attachment") then j.CFrame = base * cf else j.C0 = base * cf end
  end
  setJ(c.neck, c.neckC0, CFrame.Angles(c.look[2] or 0, c.look[1] or 0, 0))
  setJ(c.rsh, c.rshC0, CFrame.Angles(c.arm or 0, 0, 0))
  if c.fc then
    for k in pairs(FACE_KEYS) do
      local v = c.face[k] or 0
      pcall(function() c.fc[k] = v end)
    end
    -- blink
    local b = ((os.clock() * TS) % 3.1) < 0.12 and 1 or 0
    pcall(function() c.fc.LeftEyeClosed = b; c.fc.RightEyeClosed = b end)
  end
end

-- ---------------------------------------------------------------- run
H = setupChar("Hero"); B = setupChar("Baller"); D = setupChar("Director")
pcall(function() game:GetService("ContentProvider"):PreloadAsync({workspace}) end)
cam.CameraType = Enum.CameraType.Scriptable
local list = {}
local cfg = RS:FindFirstChild("ShotList")
for s in string.gmatch(cfg and cfg.Value or "A,B,C,D,E,F,G,H,I,J,K,L", "[^,]+") do table.insert(list, s) end
local START_DELAY = tonumber(RS:GetAttribute("StartDelay") or 3) or 3

local current, t0, phase = nil, nil, "wait"
local idx = 0
local wallStart = os.clock()
local GAP = 0.35          -- real seconds of black between shots
local FLASH = 0.5         -- real seconds of white at start/end

RunService:BindToRenderStep("ShotSeq", Enum.RenderPriority.Last.Value + 1, function()
  local now = os.clock()
  if phase == "wait" then
    cover.BackgroundColor3 = Color3.new(0, 0, 0); cover.BackgroundTransparency = 0
    if now - wallStart > START_DELAY then phase = "flash0"; t0 = now end
  elseif phase == "flash0" then
    cover.BackgroundColor3 = Color3.new(1, 1, 1); cover.BackgroundTransparency = 0
    if now - t0 > FLASH then phase = "gap"; t0 = now end
  elseif phase == "gap" then
    cover.BackgroundColor3 = Color3.new(0, 0, 0); cover.BackgroundTransparency = 0
    if now - t0 > GAP then
      idx += 1
      if idx > #list then phase = "flash1"; t0 = now
      else
        current = SHOTS[list[idx]]
        current.setup(); current.run(0)
        phase = "shot"; t0 = now
      end
    end
  elseif phase == "shot" then
    cover.BackgroundTransparency = 1
    local t = (now - t0) * TS
    current.run(math.min(t, current.dur))
    if t >= current.dur then phase = "gap"; t0 = now end
  elseif phase == "flash1" then
    cover.BackgroundColor3 = Color3.new(1, 1, 1); cover.BackgroundTransparency = 0
    if now - t0 > FLASH then phase = "done"; cover.BackgroundColor3 = Color3.new(0, 0, 0) end
  end
  postChar(H); postChar(B); postChar(D)
end)
