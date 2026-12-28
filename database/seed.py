"""
Idempotent database seeding script for Game Learning Analysis.

Seeds:
- 4 Game Development Frameworks (Unity, Unreal Engine, Godot, Cocos2d)
- 20 Beginner Learning Modules (5 per framework)
- 20 Practical Tasks (5 per framework)
- 40 Assessment Questions (5 Pre-Test + 5 Post-Test per framework, matched by topic)
- 1 Default Admin account (configured via SEED_ADMIN_EMAIL / SEED_ADMIN_PASSWORD)
- Clearly labelled DEMONSTRATION student dataset (`is_demo=True`) for chart previews
  (never mixed silently with actual student research records).

Usage:
    cd backend
    source venv/bin/activate
    python ../database/seed.py
"""
import os
import sys
from datetime import datetime, timedelta, timezone

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import (  # noqa: E402
    User,
    Framework,
    LearningModule,
    LearningTask,
    UserProgress,
    LearningSession,
    AssessmentQuestion,
    AssessmentAttempt,
    AssessmentAnswer,
    Feedback,
)


def utc_days_ago(days: int, hour: int = 10) -> datetime:
    base = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=days)
    return base.replace(hour=hour, minute=15, second=0, microsecond=0)


FRAMEWORKS_DATA = [
    {
        "name": "Unity",
        "slug": "unity",
        "tagline": "Industry-standard component-based 2D & 3D game engine powered by C#.",
        "description": (
            "Unity is one of the most widely adopted engines for indie, mobile, and cross-platform "
            "games. Its visual editor, rich asset ecosystem, and strongly typed C# scripting make "
            "it a structured starting point for learning modern component-based game architecture."
        ),
        "primary_language": "C#",
        "difficulty_label": "Beginner–Moderate",
        "paradigm": "Entity–Component (GameObjects & MonoBehaviours)",
        "best_for": "2D/3D indie games, mobile titles, AR/VR, cross-platform builds",
        "learning_curve_note": (
            "Requires installing Unity Hub and an Editor version (~4–8 GB). "
            "C# is approachable for students who have learned Java, C++, or Python basics."
        ),
        "official_url": "https://unity.com/learn",
        "accent_color": "#38bdf8",
        "icon_key": "unity",
        "estimated_total_hours": 5.0,
        "display_order": 1,
    },
    {
        "name": "Unreal Engine",
        "slug": "unreal-engine",
        "tagline": "High-fidelity real-time 3D engine featuring Blueprint visual scripting and C++.",
        "description": (
            "Unreal Engine powers AAA games, architectural visualizations, and cinematic scenes. "
            "Beginners can rapidly prototype interactive gameplay logic using the node-based "
            "Blueprint visual scripting system before transitioning to C++."
        ),
        "primary_language": "Blueprints / C++",
        "difficulty_label": "Moderate–Steep",
        "paradigm": "Actor–Component & Visual Node Graphs (Blueprints)",
        "best_for": "Photorealistic 3D games, AAA workflows, interactive simulations",
        "learning_curve_note": (
            "Heaviest hardware and disk footprint (~25–40 GB). Blueprints lower the coding barrier "
            "initially, though editor menus and rendering options can feel dense for newcomers."
        ),
        "official_url": "https://dev.epicgames.com/community/learning",
        "accent_color": "#a855f7",
        "icon_key": "unreal",
        "estimated_total_hours": 6.0,
        "display_order": 2,
    },
    {
        "name": "Godot",
        "slug": "godot",
        "tagline": "Lightweight, open-source 2D & 3D engine built around intuitive Node & Scene trees.",
        "description": (
            "Godot is completely free, open-source, and installs in seconds as a compact binary. "
            "Its dedicated 2D renderer, composable scene tree, and Python-like GDScript language "
            "are specifically loved by educators and first-time game developers."
        ),
        "primary_language": "GDScript (C# optional)",
        "difficulty_label": "Beginner Friendly",
        "paradigm": "Composable Node Tree & Signals",
        "best_for": "2D platformers, rapid prototyping, open-source projects, teaching",
        "learning_curve_note": (
            "Very low setup friction (~100 MB download) and runs smoothly on modest laptops "
            "including Apple Silicon Macs. GDScript syntax feels immediately familiar to Python learners."
        ),
        "official_url": "https://docs.godotengine.org/",
        "accent_color": "#22d3ee",
        "icon_key": "godot",
        "estimated_total_hours": 4.0,
        "display_order": 3,
    },
    {
        "name": "Cocos2d",
        "slug": "cocos2d",
        "tagline": "Fast, lightweight scene-graph framework focused on streamlined 2D games.",
        "description": (
            "Cocos2d (and its modern Creator/Cocos2d-x/Python lineages) specializes in nimble 2D "
            "sprite-based games with direct control over scenes, layers, actions, and animations. "
            "It emphasizes core game loops and coordinate math without heavy 3D overhead."
        ),
        "primary_language": "TypeScript / C++ / Python",
        "difficulty_label": "Moderate",
        "paradigm": "Scene Graph (Director, Scenes, Layers & Sprites)",
        "best_for": "Lightweight 2D mobile/web games, arcade classics, HTML5 builds",
        "learning_curve_note": (
            "Compact footprint and clean 2D abstractions. Documentation can vary across "
            "Cocos2d variants (Cocos2d-x, Cocos Creator, Python cocos2d), so sticking to one lineage helps."
        ),
        "official_url": "https://docs.cocos.com/",
        "accent_color": "#10b981",
        "icon_key": "cocos",
        "estimated_total_hours": 4.5,
        "display_order": 4,
    },
]


CURRICULUM = {
    "unity": [
        {
            "number": 1,
            "title": "Introduction to Unity",
            "description": "Understand what Unity is, how cross-platform game engines work, and install Unity Hub alongside an LTS Editor version.",
            "objectives": [
                "Explain the role of a game engine versus a raw programming library.",
                "Identify key Unity use cases (2D, 3D, mobile, AR/VR).",
                "Install Unity Hub and create a starter 2D (Core) project.",
            ],
            "materials": [
                {"title": "Unity Hub & LTS Setup Guide", "type": "guide", "summary": "Step-by-step installation checklist for macOS Apple Silicon (ARM64) editors.", "url": "https://docs.unity3d.com/Manual/GettingStartedInstallingHub.html"},
                {"title": "How Game Engines Render Frames", "type": "reading", "summary": "Overview of game loops, update ticks, physics ticks, and rendering pipelines.", "url": "https://learn.unity.com/"},
            ],
            "expected_outcome": "A verified Unity Hub installation with one blank 2D project created and opened successfully.",
            "estimated_minutes": 45,
            "difficulty": "beginner",
            "task": {
                "title": "Install Unity Hub & Bootstrap Your First 2D Project",
                "instructions": "Install Unity Hub, download the recommended LTS editor with Apple Silicon support, and create a new 2D (Built-In Render Pipeline or URP 2D) project named 'CapstoneStarter2D'.",
                "steps": [
                    "Download and launch Unity Hub.",
                    "Install an LTS Unity Editor release (verify ARM64 build on Apple Silicon).",
                    "Create a new 2D project named CapstoneStarter2D.",
                    "Confirm the project opens with zero Console errors.",
                ],
                "expected_outcome": "CapstoneStarter2D opens inside the Unity Editor with an empty SampleScene.",
                "estimated_minutes": 30,
                "prompt": "Note your Unity Editor version, setup time, and any installation warnings encountered.",
            },
        },
        {
            "number": 2,
            "title": "Understanding the Unity Editor",
            "description": "Tour the core editor windows—Scene, Game, Hierarchy, Inspector, Project, and Console—and practice viewport navigation.",
            "objectives": [
                "Locate and describe the purpose of the 6 primary Unity Editor panels.",
                "Use Move (W), Rotate (E), Scale (R), and Hand (Q) tools smoothly.",
                "Play, Pause, and inspect runtime state changes safely.",
            ],
            "materials": [
                {"title": "Unity Editor Interface Tour", "type": "guide", "summary": "Visual map of panels, gizmos, and docking layouts.", "url": "https://docs.unity3d.com/Manual/UsingTheEditor.html"},
                {"title": "Keyboard Shortcuts Cheat Sheet", "type": "cheatsheet", "summary": "Essential transform and navigation shortcuts for speed.", "url": "https://docs.unity3d.com/Manual/UnityHotkeys.html"},
            ],
            "expected_outcome": "Confident navigation of Scene view, panel docking, and Console debugging.",
            "estimated_minutes": 45,
            "difficulty": "beginner",
            "task": {
                "title": "Customize Editor Layout & Manipulate Starter Shapes",
                "instructions": "Arrange a comfortable 2D workspace layout, save it, place three 2D sprites (Square, Circle, Triangle), and arrange them into a neat scene using transform tools.",
                "steps": [
                    "Switch to the 2D layout and dock Console alongside Project.",
                    "Save the custom layout as 'Beginner2D'.",
                    "Create Square, Circle, and Triangle sprites via Hierarchy -> 2D Object.",
                    "Position, rotate, and tint each sprite using the Inspector.",
                ],
                "expected_outcome": "Three distinct tinted sprites neatly arranged inside the Camera viewport and visible in Game view.",
                "estimated_minutes": 25,
                "prompt": "Describe which Editor window felt most intuitive and which felt confusing at first.",
            },
        },
        {
            "number": 3,
            "title": "Creating GameObjects and Scenes",
            "description": "Master the Entity–Component model by building reusable Prefabs, attaching colliders and Rigidbody2D components, and saving multiple Scenes.",
            "objectives": [
                "Explain the relationship between GameObjects and Components.",
                "Configure Transform, SpriteRenderer, BoxCollider2D, and Rigidbody2D.",
                "Convert a configured GameObject into a reusable Prefab.",
            ],
            "materials": [
                {"title": "GameObjects, Components & Prefabs", "type": "reading", "summary": "How Unity composes behavior through attachable components.", "url": "https://docs.unity3d.com/Manual/GameObjects.html"},
                {"title": "2D Physics Fundamentals", "type": "guide", "summary": "Dynamic vs Kinematic vs Static Rigidbody2D setup.", "url": "https://docs.unity3d.com/Manual/Physics2DReference.html"},
            ],
            "expected_outcome": "A physics-enabled arena scene containing floor, walls, and reusable collectible Prefabs.",
            "estimated_minutes": 60,
            "difficulty": "easy",
            "task": {
                "title": "Build a Physics Arena Scene with Prefabs",
                "instructions": "Create a new scene named 'PlayArena' containing static ground/walls, a dynamic Player block with Rigidbody2D + BoxCollider2D, and a reusable Coin prefab placed 5 times.",
                "steps": [
                    "Save a new Scene called PlayArena under Assets/Scenes.",
                    "Add a wide Ground sprite with BoxCollider2D (static).",
                    "Add a Player sprite with Rigidbody2D and BoxCollider2D.",
                    "Create a Coin circle sprite, drag into Assets/Prefabs, and spawn 5 instances.",
                    "Press Play and verify the Player falls and rests on the Ground.",
                ],
                "expected_outcome": "Player lands cleanly on Ground without falling through; 5 Coin prefabs appear in the scene.",
                "estimated_minutes": 35,
                "prompt": "Summarize how modifying the Coin prefab affected all 5 scene instances.",
            },
        },
        {
            "number": 4,
            "title": "Basic C# scripting and object movement",
            "description": "Write MonoBehaviour scripts using Start(), Update(), Input.GetAxisRaw(), and Time.deltaTime to move a player smoothly across the screen.",
            "objectives": [
                "Distinguish between Start(), Update(), and FixedUpdate().",
                "Move a GameObject smoothly using Time.deltaTime or Rigidbody2D velocity.",
                "Expose tunable speed fields using [SerializeField].",
            ],
            "materials": [
                {"title": "Scripting in Unity with C#", "type": "guide", "summary": "Lifecycle callbacks and referencing components via GetComponent<>.", "url": "https://docs.unity3d.com/Manual/CreatingAndUsingScripts.html"},
                {"title": "Frame-Rate Independent Movement", "type": "code", "summary": "Why multiplying displacement by Time.deltaTime keeps speed consistent.", "url": "https://learn.unity.com/"},
            ],
            "expected_outcome": "A C# PlayerController script driving responsive WASD / Arrow-key movement.",
            "estimated_minutes": 75,
            "difficulty": "easy",
            "task": {
                "title": "Write & Attach PlayerController.cs",
                "instructions": "Create a C# script PlayerController.cs attached to Player that reads horizontal and vertical input and moves the Player at a configurable speed.",
                "steps": [
                    "Create Assets/Scripts/PlayerController.cs inheriting from MonoBehaviour.",
                    "Add [SerializeField] private float moveSpeed = 5f;",
                    "Read Horizontal and Vertical axes and update position or Rigidbody2D.linearVelocity.",
                    "Log a debug message in Start() confirming initialization.",
                    "Test movement smoothly in Play mode.",
                ],
                "expected_outcome": "Player moves smoothly in all 4 directions without teleporting or console errors.",
                "estimated_minutes": 40,
                "prompt": "Paste a short snippet or explain whether you used Transform.Translate or Rigidbody2D velocity.",
            },
        },
        {
            "number": 5,
            "title": "Creating a simple 2D game",
            "description": "Combine movement, trigger collisions, score tracking, UI TextMeshPro, and restart flow into a playable 2D Coin Collector mini-game.",
            "objectives": [
                "Detect collectible pickups with OnTriggerEnter2D.",
                "Display live score on a Canvas HUD.",
                "Reload the active scene with SceneManager for quick replay.",
            ],
            "materials": [
                {"title": "UI Canvas & TextMeshPro Basics", "type": "guide", "summary": "Anchoring HUD counters across screen resolutions.", "url": "https://docs.unity3d.com/Manual/UISystem.html"},
                {"title": "Build & Scene Management", "type": "reading", "summary": "Loading scenes and handling game-over reset loops.", "url": "https://docs.unity3d.com/Manual/MultiSceneEditing.html"},
            ],
            "expected_outcome": "A complete playable 2D mini-game with player movement, collectibles, score UI, and win/restart logic.",
            "estimated_minutes": 90,
            "difficulty": "intermediate",
            "task": {
                "title": "Complete & Playtest the 2D Coin Collector Game",
                "instructions": "Finish a playable loop where collecting all 5 Coin prefabs increments a live score counter and shows a win message with a Restart button.",
                "steps": [
                    "Mark Coin prefab BoxCollider2D/CircleCollider2D as Is Trigger and tag as 'Coin'.",
                    "Handle OnTriggerEnter2D to destroy collected coins and increment score.",
                    "Add a Canvas displaying 'Score: X / 5'.",
                    "Show a Win panel and wire a Restart button calling SceneManager.LoadScene.",
                    "Playtest twice from start to finish.",
                ],
                "expected_outcome": "All 5 coins can be collected, score updates live, and Restart resets the game cleanly.",
                "estimated_minutes": 50,
                "prompt": "Share your final score loop behavior and the hardest bug you resolved.",
            },
        },
    ],
    "unreal-engine": [
        {
            "number": 1,
            "title": "Introduction to Unreal Engine",
            "description": "Learn Unreal Engine's architecture, AAA rendering strengths, hardware expectations, and set up the Epic Games Launcher.",
            "objectives": [
                "Summarize Unreal Engine's strengths in real-time 3D and Blueprints.",
                "Verify hardware compatibility (disk space, RAM, GPU/Metal on macOS).",
                "Create a starter Third Person or Top Down Blueprint project.",
            ],
            "materials": [
                {"title": "Installing Unreal Engine on macOS", "type": "guide", "summary": "Disk footprint checklist and Epic Games Launcher setup.", "url": "https://dev.epicgames.com/documentation/en-us/unreal-engine/installing-unreal-engine"},
                {"title": "Blueprints vs C++ Overview", "type": "reading", "summary": "When to prototype with visual graphs vs native code.", "url": "https://dev.epicgames.com/community/learning"},
            ],
            "expected_outcome": "Unreal Engine launched with a working Blueprint starter project.",
            "estimated_minutes": 60,
            "difficulty": "beginner",
            "task": {
                "title": "Configure Epic Launcher & Launch a Starter Blueprint Project",
                "instructions": "Install Unreal Engine (or verify access) and create a starter Blueprint project named 'CapstoneUEStarter' using Scalable quality settings for smooth laptop performance.",
                "steps": [
                    "Open Epic Games Launcher and install Unreal Engine 5.x.",
                    "Create a new Games -> Blank or Third Person Blueprint project.",
                    "Disable unnecessary starter ray-tracing options if on integrated graphics.",
                    "Press Play in Editor (PIE) to confirm the default level runs.",
                ],
                "expected_outcome": "CapstoneUEStarter opens and runs smoothly in PIE mode.",
                "estimated_minutes": 40,
                "prompt": "Record your install/load duration and performance observations on your machine.",
            },
        },
        {
            "number": 2,
            "title": "Understanding the Unreal Editor",
            "description": "Explore the Level Viewport, Outliner, Details Panel, Content Drawer, Toolbar, and camera flying controls.",
            "objectives": [
                "Navigate the 3D viewport using right-click + WASD.",
                "Organize assets inside the Content Drawer folder structure.",
                "Inspect and adjust actor properties inside the Details panel.",
            ],
            "materials": [
                {"title": "Unreal Editor Interface Guide", "type": "guide", "summary": "Navigating Outliner, Details, Content Drawer, and Place Actors.", "url": "https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-editor-interface"},
                {"title": "Viewport Controls Reference", "type": "cheatsheet", "summary": "Focus (F), Move (W), Rotate (E), Scale (R), and snapping.", "url": "https://dev.epicgames.com/documentation/en-us/unreal-engine/viewport-controls-in-unreal-engine"},
            ],
            "expected_outcome": "Comfortable 3D navigation and asset organization inside Unreal Editor.",
            "estimated_minutes": 50,
            "difficulty": "beginner",
            "task": {
                "title": "Organize Folders & Build a Simple Viewport Composition",
                "instructions": "Create structured folders (Blueprints, Levels, Materials) in the Content Drawer and arrange basic geometric shapes into a small courtyard scene.",
                "steps": [
                    "Open the Content Drawer (Cmd+Space / Ctrl+Space).",
                    "Create folders: Levels, Blueprints, Materials, Meshes.",
                    "Place a floor plane, 2 cubes, and 1 sphere from Place Actors.",
                    "Align them neatly using grid snapping and test PIE camera view.",
                ],
                "expected_outcome": "Clean Content Drawer hierarchy and a lit starter composition in the viewport.",
                "estimated_minutes": 30,
                "prompt": "Note how Unreal's viewport controls compared to other tools you have used.",
            },
        },
        {
            "number": 3,
            "title": "Creating Actors and Levels",
            "description": "Understand Actors, Pawns, Player Starts, Lighting, and save a custom Level with simple collision boundaries.",
            "objectives": [
                "Distinguish between static Actors, Pawns, and Characters.",
                "Place directional lighting, skylight, and PlayerStart.",
                "Group and organize actors neatly in the Outliner.",
            ],
            "materials": [
                {"title": "Actors & Components in Unreal", "type": "reading", "summary": "Core gameplay framework hierarchy.", "url": "https://dev.epicgames.com/documentation/en-us/unreal-engine/actors-in-unreal-engine"},
                {"title": "Working with Levels", "type": "guide", "summary": "Saving, lighting, and setting default editor startup maps.", "url": "https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-levels-in-unreal-engine"},
            ],
            "expected_outcome": "A saved custom Level with lighting, walls, and a spawnable PlayerStart actor.",
            "estimated_minutes": 65,
            "difficulty": "easy",
            "task": {
                "title": "Design a Custom Playable Room Level",
                "instructions": "Create a new Level named 'ArenaLevel' with a floor, 4 boundary walls, basic sky lighting, and a PlayerStart placed safely inside the room.",
                "steps": [
                    "Create and save ArenaLevel inside Content/Levels.",
                    "Add a scaled floor mesh and 4 enclosing wall meshes.",
                    "Add Directional Light and Sky Light actors (or Basic template).",
                    "Place a PlayerStart slightly above the floor inside the arena.",
                    "Launch PIE and verify the player spawns cleanly inside the walls.",
                ],
                "expected_outcome": "Player spawns inside ArenaLevel with proper lighting and collision boundaries.",
                "estimated_minutes": 35,
                "prompt": "Describe any lighting or collision issue encountered when saving the level.",
            },
        },
        {
            "number": 4,
            "title": "Introduction to Blueprint scripting",
            "description": "Create a Blueprint Actor class using Event Graph nodes, variables, overlaps, and visual execution pins.",
            "objectives": [
                "Differentiate between Event BeginPlay, Event Tick, and Overlap events.",
                "Wire execution pins and data pins cleanly in Blueprint Editor.",
                "Create a rotating pickup actor without writing C++ code.",
            ],
            "materials": [
                {"title": "Blueprints Visual Scripting Quickstart", "type": "guide", "summary": "Building your first Blueprint Actor with Event Graph.", "url": "https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-quick-start-guide-for-unreal-engine"},
                {"title": "Variables & Overlap Events", "type": "reading", "summary": "Triggering actions when players enter collision volumes.", "url": "https://dev.epicgames.com/community/learning"},
            ],
            "expected_outcome": "A reusable rotating collectible Blueprint Actor that prints a log message on player overlap.",
            "estimated_minutes": 80,
            "difficulty": "easy",
            "task": {
                "title": "Build a Rotating Pickup Blueprint (BP_EnergyOrb)",
                "instructions": "Create BP_EnergyOrb with a Sphere mesh, Sphere Collision component, continuous rotation on Event Tick, and an OnComponentBeginOverlap node that destroys the orb.",
                "steps": [
                    "Create Blueprint Class -> Actor named BP_EnergyOrb inside Content/Blueprints.",
                    "Add a Sphere StaticMesh and a slightly larger Sphere Collision component.",
                    "In Event Graph, use Event Tick + Add Actor Local Rotation to spin gently.",
                    "Add OnComponentBeginOverlap -> Print String ('Collected!') -> Destroy Actor.",
                    "Place 3 instances inside ArenaLevel and walk into them in PIE.",
                ],
                "expected_outcome": "Orbs spin continuously and disappear with an on-screen message when touched.",
                "estimated_minutes": 45,
                "prompt": "Describe how visual node wiring compared to writing text-based code.",
            },
        },
        {
            "number": 5,
            "title": "Creating a simple interactive game",
            "description": "Add a score variable, a lightweight UMG Widget HUD, and a simple reset trigger to build a complete interactive prototype.",
            "objectives": [
                "Create and display a UMG Widget Blueprint HUD.",
                "Pass pickup events cleanly to track a live score counter.",
                "Add a goal door or completion message when all pickups are collected.",
            ],
            "materials": [
                {"title": "UMG UI Designer Quickstart", "type": "guide", "summary": "Binding score text to HUD widgets.", "url": "https://dev.epicgames.com/documentation/en-us/unreal-engine/umg-ui-designer-quick-start-guide-for-unreal-engine"},
                {"title": "Blueprint Communication Basics", "type": "reading", "summary": "Cast To vs Blueprint Interfaces.", "url": "https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprint-communication-usage-in-unreal-engine"},
            ],
            "expected_outcome": "A playable 3D orb-collection prototype featuring score HUD and completion feedback.",
            "estimated_minutes": 95,
            "difficulty": "intermediate",
            "task": {
                "title": "Finish the Interactive 3D Orb Collector Prototype",
                "instructions": "Connect BP_EnergyOrb pickups to a player/game-mode Score counter, render the live score in a UMG widget, and display a completion message at 5 orbs.",
                "steps": [
                    "Add an integer variable 'Score' inside your Character or GameMode Blueprint.",
                    "Increment Score when BP_EnergyOrb overlaps the player.",
                    "Create WBP_HUD displaying 'Orbs: X / 5' and add it to viewport on BeginPlay.",
                    "Display 'Level Complete!' when Score reaches 5.",
                    "Playtest collecting all 5 orbs in ArenaLevel.",
                ],
                "expected_outcome": "Player navigates the arena, collects 5 orbs, watches HUD increment, and sees completion status.",
                "estimated_minutes": 55,
                "prompt": "Summarize how you passed the Score update from BP_EnergyOrb to the HUD.",
            },
        },
    ],
    "godot": [
        {
            "number": 1,
            "title": "Introduction to Godot",
            "description": "Discover why Godot's open-source philosophy, tiny binary, and dedicated 2D engine make it a favorite for learning game development.",
            "objectives": [
                "Explain Godot's MIT open-source license and zero-royalty model.",
                "Compare Godot's dedicated 2D renderer to 3D-plane 2D engines.",
                "Download Godot 4 and launch a new starter project.",
            ],
            "materials": [
                {"title": "Getting Started with Godot 4", "type": "guide", "summary": "Installing Godot on macOS Apple Silicon (universal binary).", "url": "https://docs.godotengine.org/en/stable/getting_started/introduction/index.html"},
                {"title": "Godot's Node & Scene Philosophy", "type": "reading", "summary": "Why everything in Godot is a reusable scene tree.", "url": "https://docs.godotengine.org/en/stable/getting_started/step_by_step/nodes_and_scenes.html"},
            ],
            "expected_outcome": "Godot 4 open with a fresh project ready for 2D development.",
            "estimated_minutes": 35,
            "difficulty": "beginner",
            "task": {
                "title": "Install Godot 4 & Create CapstoneGodot2D",
                "instructions": "Download Godot 4, create a new project using the Compatibility renderer for broad laptop support, and open the default 2D workspace.",
                "steps": [
                    "Download the official Godot 4 macOS universal build.",
                    "Launch the Project Manager and click New Project.",
                    "Name it CapstoneGodot2D and pick Compatibility renderer.",
                    "Open the editor and inspect the clean 2D viewport.",
                ],
                "expected_outcome": "CapstoneGodot2D opens in under a minute with zero setup errors.",
                "estimated_minutes": 20,
                "prompt": "Record how fast Godot installed and opened compared to your expectations.",
            },
        },
        {
            "number": 2,
            "title": "Understanding the Godot Editor",
            "description": "Navigate the Scene dock, Inspector, FileSystem dock, Node Signals tab, and integrated Script Editor.",
            "objectives": [
                "Switch effortlessly between 2D, 3D, Script, and AssetLib workspaces.",
                "Read node properties and attach signals in the Node dock.",
                "Use the built-in searchable documentation right inside Godot.",
            ],
            "materials": [
                {"title": "First Look at the Godot Editor", "type": "guide", "summary": "Complete overview of docks and integrated script editor.", "url": "https://docs.godotengine.org/en/stable/getting_started/introduction/first_look_at_the_editor.html"},
                {"title": "Using Signals", "type": "reading", "summary": "Observer pattern built directly into every Godot Node.", "url": "https://docs.godotengine.org/en/stable/getting_started/step_by_step/signals.html"},
            ],
            "expected_outcome": "Fluency locating nodes, properties, signals, and built-in API docs.",
            "estimated_minutes": 40,
            "difficulty": "beginner",
            "task": {
                "title": "Build a Simple UI Scene Using Built-In Nodes",
                "instructions": "Create a Control scene containing a Label and a Button, arrange them cleanly in the 2D viewport, and test pressing the button with F6 (Run Current Scene).",
                "steps": [
                    "Create a new scene with root node Control named 'WelcomeScreen'.",
                    "Add a Label reading 'Hello Godot!' and a Button reading 'Click Me'.",
                    "Center both nodes using Anchor Presets.",
                    "Save as welcome.tscn and run the scene.",
                ],
                "expected_outcome": "welcome.tscn launches smoothly showing a centered label and clickable button.",
                "estimated_minutes": 25,
                "prompt": "Share what stood out about Godot's integrated workspace.",
            },
        },
        {
            "number": 3,
            "title": "Creating Nodes and Scenes",
            "description": "Compose nested scenes using Node2D, CharacterBody2D, Sprite2D, StaticBody2D, CollisionShape2D, and Area2D.",
            "objectives": [
                "Build modular sub-scenes (Player, Collectible, Arena).",
                "Assign collision shapes cleanly to physics bodies.",
                "Instance child scenes inside a main game scene.",
            ],
            "materials": [
                {"title": "Nodes and Scenes Deep Dive", "type": "reading", "summary": "How reusable .tscn files encourage clean architecture.", "url": "https://docs.godotengine.org/en/stable/getting_started/step_by_step/nodes_and_scenes.html"},
                {"title": "PhysicsBody2D Overview", "type": "guide", "summary": "Choosing between StaticBody2D, RigidBody2D, CharacterBody2D, and Area2D.", "url": "https://docs.godotengine.org/en/stable/tutorials/physics/physics_introduction.html"},
            ],
            "expected_outcome": "Reusable player.tscn and coin.tscn instanced inside main.tscn.",
            "estimated_minutes": 50,
            "difficulty": "easy",
            "task": {
                "title": "Create Composable Player, Coin & Arena Scenes",
                "instructions": "Build three reusable scenes: player.tscn (CharacterBody2D), coin.tscn (Area2D), and main.tscn containing boundary walls plus 5 instanced coins.",
                "steps": [
                    "Create player.tscn with CharacterBody2D -> Sprite2D (icon.svg) + CollisionShape2D.",
                    "Create coin.tscn with Area2D -> Sprite2D/ColorRect + CircleShape2D.",
                    "Create main.tscn with StaticBody2D floor/walls.",
                    "Instance player.tscn once and coin.tscn 5 times inside main.tscn.",
                ],
                "expected_outcome": "main.tscn cleanly nests Player and 5 Coins with zero yellow warning triangles.",
                "estimated_minutes": 30,
                "prompt": "Explain how instancing .tscn scenes compares to Unity prefabs or UE Blueprints.",
            },
        },
        {
            "number": 4,
            "title": "Introduction to GDScript",
            "description": "Write clean Python-inspired GDScript using _ready(), _physics_process(delta), Input.get_vector(), and move_and_slide().",
            "objectives": [
                "Use indentation-based GDScript syntax and static type hints.",
                "Map movement actions in Project Settings -> Input Map.",
                "Emit and connect custom signals between scenes.",
            ],
            "materials": [
                {"title": "GDScript Reference", "type": "guide", "summary": "Variables, functions, @export properties, and lifecycle hooks.", "url": "https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html"},
                {"title": "2D Movement Cheat Sheet", "type": "cheatsheet", "summary": "Top-down CharacterBody2D movement with Input.get_vector().", "url": "https://docs.godotengine.org/en/stable/tutorials/2d/2d_movement.html"},
            ],
            "expected_outcome": "Smooth 8-directional CharacterBody2D movement with collision resolution.",
            "estimated_minutes": 60,
            "difficulty": "easy",
            "task": {
                "title": "Script Top-Down Player Movement in GDScript",
                "instructions": "Attach player.gd to CharacterBody2D, define an exported speed variable, read WASD/Arrow keys using Input.get_vector(), and call move_and_slide().",
                "steps": [
                    "Attach a new script player.gd to Player root node.",
                    "Declare @export var speed: float = 280.0.",
                    "Compute direction = Input.get_vector('ui_left', 'ui_right', 'ui_up', 'ui_down').",
                    "Set velocity = direction * speed and call move_and_slide().",
                    "Run main.tscn and verify collision against walls.",
                ],
                "expected_outcome": "Player glides smoothly in 8 directions and stops neatly against StaticBody2D walls.",
                "estimated_minutes": 35,
                "prompt": "Note how readable GDScript felt compared to C# or Blueprints.",
            },
        },
        {
            "number": 5,
            "title": "Creating a simple 2D game",
            "description": "Connect coin Area2D signals to a main game script, track score on a CanvasLayer HUD, and wire a one-click restart button.",
            "objectives": [
                "Connect Area2D body_entered signals cleanly in code or the editor.",
                "Update CanvasLayer Label text dynamically as score changes.",
                "Reload the active scene with get_tree().reload_current_scene().",
            ],
            "materials": [
                {"title": "Your First 2D Game (Official)", "type": "guide", "summary": "Putting together gameplay loop, HUD, and restarts.", "url": "https://docs.godotengine.org/en/stable/getting_started/first_2d_game/index.html"},
                {"title": "HUD & CanvasLayer Guide", "type": "reading", "summary": "Keeping UI fixed while game scenes run.", "url": "https://docs.godotengine.org/en/stable/tutorials/ui/index.html"},
            ],
            "expected_outcome": "Playable Godot 2D collectible game with live score HUD and replay button.",
            "estimated_minutes": 75,
            "difficulty": "intermediate",
            "task": {
                "title": "Complete & Test Your Godot 2D Coin Collector",
                "instructions": "Connect coin pickups using signals, queue_free() collected coins, update the HUD score label, and show a Win message with a Restart button.",
                "steps": [
                    "Connect coin.tscn's body_entered signal to remove the coin and emit 'collected'.",
                    "Increment score in main.gd whenever a coin signal fires.",
                    "Add a CanvasLayer with a Score Label updating to 'Score: X / 5'.",
                    "Add a Restart Button calling get_tree().reload_current_scene().",
                    "Playtest collecting all 5 coins and restarting twice.",
                ],
                "expected_outcome": "Clean signal-driven 2D game loop with score tracking and instant restart.",
                "estimated_minutes": 45,
                "prompt": "Describe how Godot signals helped decouple coins from the HUD.",
            },
        },
    ],
    "cocos2d": [
        {
            "number": 1,
            "title": "Introduction to Cocos2d",
            "description": "Explore the Cocos2d family (Cocos2d-x, Cocos Creator, Python cocos2d) and learn the classic Scene Graph architecture.",
            "objectives": [
                "Understand the Director -> Scene -> Layer -> Sprite hierarchy.",
                "Identify where Cocos2d excels (lightweight 2D mobile & HTML5 games).",
                "Differentiate Cocos Creator (visual editor) from code-first Cocos2d.",
            ],
            "materials": [
                {"title": "Cocos2d Architecture Overview", "type": "reading", "summary": "How the Director manages scene transitions and frame loops.", "url": "https://docs.cocos.com/creator/manual/en/"},
                {"title": "Choosing a Cocos2d Lineage", "type": "guide", "summary": "Comparing Cocos Creator (TypeScript), Cocos2d-x (C++), and Python cocos2d.", "url": "https://www.cocos.com/en/creator"},
            ],
            "expected_outcome": "Clear understanding of Cocos2d's scene-graph design and chosen dev tool installed.",
            "estimated_minutes": 45,
            "difficulty": "beginner",
            "task": {
                "title": "Set Up Your Cocos2d Starter Project",
                "instructions": "Install Cocos Creator (via Cocos Dashboard) or set up the Python cocos2d / Cocos2d-x starter template and verify a blank window launches cleanly.",
                "steps": [
                    "Choose one Cocos2d setup (recommended: Cocos Creator with TypeScript).",
                    "Create a new Empty 2D project named 'CapstoneCocos2D'.",
                    "Launch the preview window in browser or simulator.",
                    "Confirm a clean blank canvas runs at stable FPS.",
                ],
                "expected_outcome": "Working Cocos2d starter project running in preview without errors.",
                "estimated_minutes": 30,
                "prompt": "Specify which Cocos2d variant you used and any documentation gaps you noticed.",
            },
        },
        {
            "number": 2,
            "title": "Understanding the development environment",
            "description": "Learn the Asset panel, Node Tree/Hierarchy, Scene Canvas, Inspector, and Console/Preview workflow.",
            "objectives": [
                "Organize sprites, scripts, and scenes inside the Assets folder.",
                "Understand coordinate systems and anchor points in 2D space.",
                "Inspect live FPS and debug logs during preview runs.",
            ],
            "materials": [
                {"title": "Cocos Creator Interface Guide", "type": "guide", "summary": "Hierarchy, Assets, Inspector, and Scene canvas tour.", "url": "https://docs.cocos.com/creator/manual/en/editor/"},
                {"title": "2D Coordinate Systems & Anchors", "type": "reading", "summary": "Origin placement, parent/child transforms, and anchor math.", "url": "https://docs.cocos.com/"},
            ],
            "expected_outcome": "Ability to structure assets, position nodes via anchor points, and debug in console.",
            "estimated_minutes": 45,
            "difficulty": "beginner",
            "task": {
                "title": "Configure Canvas Resolution & Folder Structure",
                "instructions": "Organize Assets into Scenes, Scripts, and Sprites folders, configure a 1280x720 2D design resolution, and preview a styled title label on canvas.",
                "steps": [
                    "Create Scenes, Scripts, and Sprites folders inside Assets.",
                    "Set design resolution to 1280x720 in Project Settings.",
                    "Add a Label node reading 'Cocos2D Sandbox' centered on canvas.",
                    "Run preview and inspect Console output.",
                ],
                "expected_outcome": "Preview displays a crisp centered title at 1280x720 resolution.",
                "estimated_minutes": 25,
                "prompt": "Share how Cocos2d's coordinate/anchor model felt compared to CSS or other engines.",
            },
        },
        {
            "number": 3,
            "title": "Creating Scenes and Sprites",
            "description": "Build game scenes containing background layers, character sprites, collectible sprites, and parent-child hierarchies.",
            "objectives": [
                "Create a Sprite node and adjust texture, color tint, scale, and z-order.",
                "Understand parent-child relative positioning in a scene graph.",
                "Save and switch between a Title scene and a Play scene.",
            ],
            "materials": [
                {"title": "Working with Scenes & Nodes", "type": "reading", "summary": "Scene graph traversal and draw-order basics.", "url": "https://docs.cocos.com/creator/manual/en/concepts/scene/"},
                {"title": "Sprites & Texture Management", "type": "guide", "summary": "Importing PNG assets and managing sprite frames.", "url": "https://docs.cocos.com/creator/manual/en/asset/sprite-frame.html"},
            ],
            "expected_outcome": "A structured PlayScene containing a player sprite, 5 collectible sprites, and clean layering.",
            "estimated_minutes": 55,
            "difficulty": "easy",
            "task": {
                "title": "Assemble PlayScene with Layered Sprites",
                "instructions": "Create a scene named 'PlayScene' with a background layer, a Player sprite node, and 5 Coin sprite nodes organized inside a parent 'Collectibles' node.",
                "steps": [
                    "Save a new scene called PlayScene inside Assets/Scenes.",
                    "Create a background node tinted dark navy.",
                    "Add a Player sprite centered on the Canvas.",
                    "Create a parent node 'Collectibles' holding 5 positioned Coin sprites.",
                ],
                "expected_outcome": "PlayScene renders cleanly with clear foreground/background z-order.",
                "estimated_minutes": 30,
                "prompt": "Describe how grouping coins under a parent node helped organize the scene.",
            },
        },
        {
            "number": 4,
            "title": "Basic programming and object movement",
            "description": "Attach a script component implementing start(), update(deltaTime), and keyboard listeners to move the Player sprite smoothly.",
            "objectives": [
                "Bind KEY_DOWN and KEY_UP events cleanly.",
                "Update node position using deltaTime for frame-rate independence.",
                "Clamp the player sprite inside the visible canvas boundaries.",
            ],
            "materials": [
                {"title": "Scripting Lifecycle (TypeScript)", "type": "guide", "summary": "onLoad, start, update(dt), and onDestroy hooks.", "url": "https://docs.cocos.com/creator/manual/en/scripting/life-cycle-callbacks.html"},
                {"title": "Keyboard Input Handling", "type": "code", "summary": "Listening to directional keys cleanly without frame stutter.", "url": "https://docs.cocos.com/creator/manual/en/scripting/events.html"},
            ],
            "expected_outcome": "Responsive keyboard-driven sprite movement constrained inside the screen bounds.",
            "estimated_minutes": 65,
            "difficulty": "easy",
            "task": {
                "title": "Implement Smooth Keyboard Movement Script",
                "instructions": "Write a PlayerMovement script attached to the Player node that moves smoothly with WASD/Arrow keys using deltaTime and clamps coordinates inside the viewport.",
                "steps": [
                    "Create Assets/Scripts/PlayerMovement (TS/JS/C++/Python matching setup).",
                    "Track active directional input flags in key down/up handlers.",
                    "Update position inside update(dt) multiplied by configurable speed.",
                    "Clamp X and Y coordinates so the sprite cannot leave the canvas.",
                ],
                "expected_outcome": "Player sprite responds smoothly to keys and stays inside screen bounds.",
                "estimated_minutes": 35,
                "prompt": "Explain how you kept movement speed consistent across varying frame rates.",
            },
        },
        {
            "number": 5,
            "title": "Creating a simple 2D game",
            "description": "Implement bounding-box / distance collision detection, collectible scoring, win HUD text, and a Replay button.",
            "objectives": [
                "Detect sprite overlap using bounding boxes or Euclidean distance.",
                "Update UI score text dynamically on each pickup.",
                "Reload PlayScene cleanly for instant replayability.",
            ],
            "materials": [
                {"title": "Collision & Distance Checks in 2D", "type": "reading", "summary": "AABB overlap checks vs circle-radius distance checks.", "url": "https://docs.cocos.com/"},
                {"title": "Building & Previewing Web/Mobile", "type": "guide", "summary": "Exporting lightweight HTML5 builds.", "url": "https://docs.cocos.com/creator/manual/en/editor/publish/"},
            ],
            "expected_outcome": "A playable lightweight 2D Coin Collector game with scoring and reset flow.",
            "estimated_minutes": 80,
            "difficulty": "intermediate",
            "task": {
                "title": "Complete & Test Your Cocos2d 2D Game Loop",
                "instructions": "Check overlap between the Player sprite and all 5 Coins, remove collected coins, update a live score Label, and provide a Restart button reloading PlayScene.",
                "steps": [
                    "Run overlap check between Player and active Coin nodes inside update(dt).",
                    "Hide/destroy collected coins and increment score.",
                    "Update the HUD Label to show 'Score: X / 5'.",
                    "Add a Restart button that reloads PlayScene cleanly.",
                    "Playtest twice and verify reset behavior.",
                ],
                "expected_outcome": "All 5 coins collect reliably, score reaches 5/5, and Restart resets the game.",
                "estimated_minutes": 45,
                "prompt": "Summarize the main advantage or challenge you experienced with Cocos2d.",
            },
        },
    ],
}


# 5 matched topic tags per framework: architecture, editor, scene_hierarchy, scripting, gameplay_2d
QUESTIONS_DATA = {
    "unity": {
        "pre": [
            ("architecture", "easy", "What is the primary programming language used for scripting in Unity?",
             "Python", "C#", "Ruby", "PHP", "B", "Unity uses C# as its primary scripting language via MonoBehaviour classes."),
            ("editor", "easy", "Which Unity Editor window displays a hierarchical list of every GameObject in the active Scene?",
             "Console", "Hierarchy", "Asset Store", "Profiler", "B", "The Hierarchy window lists every GameObject currently placed in the active Scene."),
            ("scene_hierarchy", "easy", "In Unity, what fundamental container holds Components such as Transform, SpriteRenderer, and Colliders?",
             "SceneFile", "GameObject", "TextureAtlas", "Namespace", "B", "Every entity in a Unity scene is a GameObject composed of attached Components."),
            ("scripting", "medium", "Which Unity MonoBehaviour method is automatically called once per rendered frame?",
             "Start()", "Awake()", "Update()", "OnDestroy()", "C", "Update() runs once per frame and is commonly used for input polling and non-physics updates."),
            ("gameplay_2d", "medium", "To detect overlaps between two 2D colliders without causing a physical bounce, which property should be enabled?",
             "Is Static", "Is Trigger", "Freeze Rotation", "Flip X", "B", "Enabling Is Trigger switches collision callbacks to trigger events such as OnTriggerEnter2D."),
        ],
        "post": [
            ("architecture", "easy", "Why do developers typically attach multiple small C# scripts to a GameObject instead of one giant script?",
             "Unity forbids more than 50 lines per script", "Component-based modularity improves reusability and maintenance", "C# does not support loops", "Sprites only render on small scripts", "B", "Unity follows a component-based architecture so focused scripts can be reused cleanly across GameObjects."),
            ("editor", "easy", "If you need to inspect or tweak a GameObject's position, color, or script [SerializeField] values, which window do you use?",
             "Inspector", "Console", "Build Settings", "Package Manager", "A", "The Inspector exposes editable fields and component properties for the selected GameObject."),
            ("scene_hierarchy", "easy", "What is the main advantage of converting a configured Coin GameObject into a Prefab?",
             "It disables physics globally", "Editing the Prefab updates all linked instances consistently", "It converts C# into C++", "It reduces scene count to zero", "B", "Prefabs act as reusable templates so design or logic updates propagate to all instances."),
            ("scripting", "medium", "Why should displacement inside Update() be multiplied by Time.deltaTime?",
             "To double movement speed on fast monitors", "To keep movement speed consistent across different frame rates", "To enable gravity automatically", "To pause the Console log", "B", "Time.deltaTime equals the seconds elapsed since the last frame, ensuring frame-rate independent movement."),
            ("gameplay_2d", "medium", "Which Unity callback runs when a Player enters a Coin's 2D trigger collider?",
             "OnTriggerEnter2D", "OnSceneLoaded", "OnMouseExit", "OnStartFrame", "A", "OnTriggerEnter2D(Collider2D other) fires when another 2D collider enters a trigger volume."),
        ],
    },
    "unreal-engine": {
        "pre": [
            ("architecture", "easy", "Which visual node-based scripting system allows beginners to create gameplay logic in Unreal Engine?",
             "GDScript", "Blueprints", "ShaderLab", "ActionScript", "B", "Blueprints provide a node-based visual scripting graph inside Unreal Engine."),
            ("editor", "easy", "Which Unreal Editor panel lets you search and organize assets such as Blueprints, Levels, and Materials?",
             "Content Drawer", "Output Log", "World Settings", "Animation Curve", "A", "The Content Drawer holds all project assets organized into folders."),
            ("scene_hierarchy", "easy", "In Unreal Engine terminology, what is the base class for objects that can be placed into a Level?",
             "Node2D", "Actor", "Sprite", "Canvas", "B", "Actors are the base objects placed and transformed inside Unreal Engine Levels."),
            ("scripting", "medium", "In a Blueprint Event Graph, which execution event fires continuously on every frame?",
             "Event BeginPlay", "Event Tick", "Event Destroyed", "Event Constructed", "B", "Event Tick fires every frame with a Delta Seconds output."),
            ("gameplay_2d", "medium", "Which Unreal toolset is primarily used to build in-game HUD elements like score counters and buttons?",
             "Niagara", "UMG (Unreal Motion Graphics)", "Chaos Physics", "Lumen", "B", "UMG Widget Blueprints are Unreal Engine's UI creation framework."),
        ],
        "post": [
            ("architecture", "easy", "When learning Unreal Engine, what makes Blueprints especially helpful before transitioning to C++?",
             "Blueprints eliminate all level design", "They teach Unreal's class hierarchy and event flow visually without syntax barriers", "They shrink engine size to 10 MB", "They replace all 3D meshes", "B", "Blueprints expose Unreal's actual Actor/Component API visually, smoothing the path to C++."),
            ("editor", "easy", "Where do you edit exposed properties, collision presets, and transforms of an Actor selected in the Level?",
             "Details Panel", "Content Drawer", "Toolbar", "Plugin Browser", "A", "The Details Panel shows editable properties for whichever Actor or component is currently selected."),
            ("scene_hierarchy", "easy", "Which special Actor defines the exact location and orientation where a player spawns in a Level?",
             "LightmassVolume", "PlayerStart", "SkySphere", "DecalActor", "B", "PlayerStart designates the spawn transform for player controllers entering a Level."),
            ("scripting", "medium", "Which Blueprint event is best for destroying a pickup orb only when the player touches it?",
             "OnComponentBeginOverlap", "Event Tick", "Event BeginPlay", "ReceiveEndPlay", "A", "Overlap events fire precisely when a collision volume interacts with another actor."),
            ("gameplay_2d", "medium", "How does a typical UE5 prototype display live score updates on screen during gameplay?",
             "Saving to a PDF every frame", "Updating a text binding/method inside a UMG Widget added to viewport", "Editing project config files", "Renaming the Level file", "B", "A UMG Widget Blueprint added via Add to Viewport displays live game state such as Score."),
        ],
    },
    "godot": {
        "pre": [
            ("architecture", "easy", "What is Godot's primary built-in scripting language designed to resemble Python?",
             "Lua", "GDScript", "Swift", "Rust", "B", "GDScript is Godot's purpose-built, Python-inspired scripting language."),
            ("editor", "easy", "Which Godot licensing model allows students and studios to use the engine freely with zero royalties?",
             "MIT Open-Source License", "Annual Subscription", "Per-Seat Royalty", "Proprietary Closed License", "A", "Godot is free and open-source under the permissive MIT license."),
            ("scene_hierarchy", "easy", "In Godot, games are constructed by nesting building blocks called what?",
             "Prefabs & Shaders", "Nodes inside Scenes", "Actors inside Blueprints", "Activities & Intents", "B", "Godot organizes games as trees of Nodes saved into reusable Scenes (.tscn)."),
            ("scripting", "medium", "Which GDScript lifecycle function is recommended for physics and CharacterBody2D movement?",
             "_ready()", "_physics_process(delta)", "_exit_tree()", "_init()", "B", "_physics_process(delta) runs at a fixed physics tick rate for reliable collision handling."),
            ("gameplay_2d", "medium", "How do Godot nodes commonly notify other nodes when an event such as collecting a coin occurs?",
             "Signals", "SQL Triggers", "Cron Jobs", "Webhooks", "A", "Signals implement the observer pattern cleanly inside Godot."),
        ],
        "post": [
            ("architecture", "easy", "Why does Godot often feel lighter for beginners working on laptops compared to AAA 3D engines?",
             "It cannot export games", "Compact binary, dedicated 2D engine, and minimal setup overhead", "It skips collision math", "It requires cloud compilation", "B", "Godot's tiny executable and fast editor load reduce friction for first-time developers."),
            ("editor", "easy", "In which dock do you view and connect built-in Signals (such as body_entered or pressed) for a selected node?",
             "Node Dock", "FileSystem Dock", "Output Console", "Import Tab", "A", "The Node Dock displays both Signals and Groups for the currently selected node."),
            ("scene_hierarchy", "easy", "Why is saving coin.tscn separately and instancing it 5 times inside main.tscn considered best practice?",
             "Godot only permits 1 Node2D per file", "Changes to coin.tscn propagate to all instances automatically", "It removes the need for CollisionShape2D", "It converts 2D sprites to 3D", "B", "Scene instancing enables modular composition and effortless updates across duplicates."),
            ("scripting", "medium", "Which built-in CharacterBody2D method moves the player using its velocity property and handles wall sliding?",
             "move_and_slide()", "teleport_body()", "rigid_impulse()", "apply_gravity()", "A", "move_and_slide() moves a CharacterBody2D according to velocity and resolves collisions cleanly."),
            ("gameplay_2d", "medium", "Which GDScript call safely removes a collected Coin node at the end of the current frame?",
             "delete_now()", "queue_free()", "stop_node()", "hide_tree()", "B", "queue_free() safely schedules node deletion after frame physics complete."),
        ],
    },
    "cocos2d": {
        "pre": [
            ("architecture", "easy", "What core architectural pattern does Cocos2d use to organize screens, backgrounds, and sprites?",
             "Scene Graph", "Relational Tables", "Microservices", "REST Controllers", "A", "Cocos2d relies on a Scene Graph hierarchy managed by the Director/Engine."),
            ("editor", "easy", "Which game category is Cocos2d primarily specialized for?",
             "Heavy ray-traced AAA simulations", "Lightweight 2D mobile and web games", "CAD engineering software", "Database administration", "B", "Cocos2d excels at crisp, fast 2D sprite games on mobile and HTML5 platforms."),
            ("scene_hierarchy", "easy", "In classic Cocos2d terminology, what object displays a 2D image texture inside a scene or layer?",
             "Sprite", "Terrain", "Lightmap", "ColliderMesh", "A", "Sprites render 2D textures and can be transformed, tinted, and animated."),
            ("scripting", "medium", "Why do Cocos2d movement loops receive a deltaTime (dt) parameter?",
             "To count total mouse clicks", "To scale displacement consistently regardless of frame rate", "To encrypt assets", "To pause audio playback", "B", "Multiplying speed by dt ensures smooth, consistent motion across devices."),
            ("gameplay_2d", "medium", "What simple geometric test checks whether two rectangular 2D sprites overlap?",
             "Axis-Aligned Bounding Box (AABB) check", "SQL JOIN", "Binary Search", "Bubble Sort", "A", "AABB checks compare bounding rectangles along X and Y axes to detect overlap efficiently."),
        ],
        "post": [
            ("architecture", "easy", "What advantage does Cocos2d's focused 2D design offer to beginners learning game loops?",
             "No coding or math is ever needed", "Direct control over scenes, sprites, and coordinates without heavy 3D pipeline overhead", "Automatic multiplayer servers", "Built-in AAA motion capture", "B", "Cocos2d lets learners focus directly on core 2D coordinates, loops, and sprite behavior."),
            ("editor", "easy", "Setting a consistent design resolution (such as 1280×720) helps primarily with what?",
             "Consistent visual layout scaling across screens", "Faster internet downloads", "Automatic voice acting", "Higher database speed", "A", "Design resolutions anchor canvas coordinates consistently across device aspect ratios."),
            ("scene_hierarchy", "easy", "If five Coin sprites are placed as children of a parent 'Collectibles' node, what happens when the parent moves?",
             "Nothing changes", "All five child Coins move relative to the parent's transform", "Coins are deleted", "Canvas resets to 0x0", "B", "Scene graphs propagate parent transformations down to all child nodes."),
            ("scripting", "medium", "Why should developers clamp player sprite coordinates inside update(dt)?",
             "To keep the sprite from moving outside the visible play area", "To double texture resolution", "To disable keyboard input", "To clear console logs", "A", "Clamping X/Y positions keeps the player cleanly constrained inside viewport boundaries."),
            ("gameplay_2d", "medium", "Which step completes a replayable 2D game loop after all collectibles are gathered?",
             "Leaving the screen frozen forever", "Updating score HUD and providing a Restart trigger that reloads the Play scene", "Deleting project assets", "Disabling scripts permanently", "B", "Displaying completion feedback plus a clean scene reload delivers a full game loop."),
        ],
    },
}


# Clearly labelled DEMO student records (`is_demo=True`) for research preview
DEMO_STUDENTS = [
    {
        "full_name": "Aarav Sharma (Demo)",
        "email": "demo.aarav@gamelearn.edu",
        "institution": "Demo B.Tech CSE Cohort",
        "experience_level": "complete_beginner",
        "stats": {
            "godot": (5, 3.1, 40, 80, 2.0, 5, "Godot opened instantly on my MacBook and GDScript felt super approachable like Python."),
            "unity": (4, 4.4, 40, 80, 3.2, 4, "C# structure made sense after module 3, though initial editor setup took longer."),
            "unreal-engine": (3, 5.2, 20, 60, 4.1, 3, "Blueprints were fun visually, yet the large install and dense menus slowed me down."),
            "cocos2d": (4, 3.8, 40, 80, 3.0, 4, "Clean 2D sprite workflow; finding matching tutorials for the same version took effort."),
        },
    },
    {
        "full_name": "Priya Nair (Demo)",
        "email": "demo.priya@gamelearn.edu",
        "institution": "Demo B.Tech CSE Cohort",
        "experience_level": "some_programming",
        "stats": {
            "godot": (5, 2.8, 60, 100, 1.8, 5, "Signals and nested .tscn scenes made building the Coin Collector effortless."),
            "unity": (5, 4.1, 60, 100, 2.8, 5, "Prefabs and TextMeshPro HUD felt very professional and structured."),
            "unreal-engine": (4, 5.6, 40, 80, 3.8, 4, "Impressive 3D lighting; compiling shaders and managing Blueprint casts required patience."),
            "cocos2d": (4, 3.5, 40, 80, 2.9, 4, "Fast HTML5 preview and straightforward coordinate clamping."),
        },
    },
    {
        "full_name": "Rohan Verma (Demo)",
        "email": "demo.rohan@gamelearn.edu",
        "institution": "Demo B.Tech CSE Cohort",
        "experience_level": "complete_beginner",
        "stats": {
            "godot": (4, 3.3, 40, 80, 2.2, 4, "Loved the built-in docs and lightweight editor."),
            "unity": (4, 4.8, 40, 80, 3.4, 4, "Time.deltaTime and triggers clicked after completing the movement task."),
            "unreal-engine": (2, 4.9, 20, 60, 4.4, 3, "Strong visuals, though steeper learning curve for a first-time game creator."),
            "cocos2d": (3, 3.9, 20, 60, 3.5, 3, "Straightforward sprites, but less beginner-friendly debugging than Godot."),
        },
    },
    {
        "full_name": "Sneha Reddy (Demo)",
        "email": "demo.sneha@gamelearn.edu",
        "institution": "Demo B.Tech CSE Cohort",
        "experience_level": "basic_gamedev",
        "stats": {
            "godot": (5, 2.5, 60, 100, 1.9, 5, "Fastest prototyping experience among all four frameworks tested."),
            "unity": (5, 3.9, 60, 100, 2.7, 5, "Great documentation and ecosystem; C# skills transfer nicely beyond games."),
            "unreal-engine": (5, 5.1, 40, 80, 3.5, 4, "Blueprints made interactive 3D pickups genuinely exciting once I learned the editor."),
            "cocos2d": (5, 3.2, 60, 80, 2.6, 4, "Minimal overhead made core 2D collision math crystal clear."),
        },
    },
    {
        "full_name": "Karthik Menon (Demo)",
        "email": "demo.karthik@gamelearn.edu",
        "institution": "Demo B.Tech CSE Cohort",
        "experience_level": "some_programming",
        "stats": {
            "godot": (5, 3.0, 40, 80, 2.1, 5, "Clear scene hierarchy and fast playtest turnaround."),
            "unity": (4, 4.5, 40, 80, 3.1, 4, "Solid tooling and clear Inspector feedback."),
            "unreal-engine": (3, 5.4, 40, 60, 4.0, 3, "Heavy on laptop battery and storage, though Blueprints are powerful."),
            "cocos2d": (4, 3.6, 40, 80, 2.8, 4, "Good lightweight option for arcade-style 2D builds."),
        },
    },
]


def seed_all(include_demo_data: bool = True):
    print("Starting database seed for game_learning_analysis...")

    # 1. Admin Account
    admin_email = os.getenv("SEED_ADMIN_EMAIL", "admin@gamelearn.edu").strip().lower()
    admin_password = os.getenv("SEED_ADMIN_PASSWORD", "ChangeMeAdmin!2026")
    admin = User.query.filter_by(email=admin_email).first()
    if not admin:
        admin = User(
            full_name="Platform Administrator",
            email=admin_email,
            role="admin",
            institution="Capstone Research Team",
            experience_level="basic_gamedev",
            bio="Administrator account for managing frameworks, modules, tasks, assessments, and research analytics.",
            is_demo=False,
            is_active=True,
        )
        admin.set_password(admin_password)
        db.session.add(admin)
        db.session.flush()
        print(f"  + Created admin account: {admin_email}")
    else:
        print(f"  = Admin account already exists: {admin_email}")

    # 2. Frameworks
    fw_map = {}
    for fw_data in FRAMEWORKS_DATA:
        fw = Framework.query.filter_by(slug=fw_data["slug"]).first()
        if not fw:
            fw = Framework(**fw_data)
            db.session.add(fw)
            db.session.flush()
            print(f"  + Created framework: {fw.name}")
        fw_map[fw.slug] = fw

    # 3. Learning Modules & Practical Tasks (20 modules + 20 tasks)
    tasks_by_fw = {}
    for slug, modules_list in CURRICULUM.items():
        fw = fw_map[slug]
        tasks_by_fw[slug] = []
        for item in modules_list:
            mod = LearningModule.query.filter_by(
                framework_id=fw.id, module_number=item["number"]
            ).first()
            if not mod:
                mod = LearningModule(
                    framework_id=fw.id,
                    module_number=item["number"],
                    title=item["title"],
                    description=item["description"],
                    objectives=item["objectives"],
                    learning_materials=item["materials"],
                    expected_outcome=item["expected_outcome"],
                    estimated_minutes=item["estimated_minutes"],
                    difficulty_level=item["difficulty"],
                    is_published=True,
                )
                db.session.add(mod)
                db.session.flush()

            t_info = item["task"]
            task = LearningTask.query.filter_by(
                framework_id=fw.id, task_number=item["number"]
            ).first()
            if not task:
                task = LearningTask(
                    module_id=mod.id,
                    framework_id=fw.id,
                    task_number=item["number"],
                    title=t_info["title"],
                    instructions=t_info["instructions"],
                    steps=t_info["steps"],
                    expected_outcome=t_info["expected_outcome"],
                    estimated_minutes=t_info["estimated_minutes"],
                    submission_prompt=t_info["prompt"],
                )
                db.session.add(task)
                db.session.flush()
            tasks_by_fw[slug].append(task)
    print("  + Verified 4 frameworks, 20 learning modules, and 20 practical tasks.")

    # 4. Assessment Questions (5 Pre + 5 Post per framework = 40 questions)
    questions_by_fw = {}
    for slug, groups in QUESTIONS_DATA.items():
        fw = fw_map[slug]
        questions_by_fw[slug] = {"pre": [], "post": []}
        for a_type in ("pre", "post"):
            for idx, qtuple in enumerate(groups[a_type], start=1):
                topic, diff, text, a, b, c, d, correct, exp = qtuple
                existing = AssessmentQuestion.query.filter_by(
                    framework_id=fw.id,
                    assessment_type=a_type,
                    question_order=idx,
                ).first()
                if not existing:
                    existing = AssessmentQuestion(
                        framework_id=fw.id,
                        assessment_type=a_type,
                        question_text=text,
                        option_a=a,
                        option_b=b,
                        option_c=c,
                        option_d=d,
                        correct_option=correct,
                        explanation=exp,
                        topic_tag=topic,
                        difficulty=diff,
                        question_order=idx,
                        is_active=True,
                    )
                    db.session.add(existing)
                    db.session.flush()
                questions_by_fw[slug][a_type].append(existing)
    print("  + Verified 40 matched pre-test / post-test assessment questions.")

    # 5. Demo Dataset (`is_demo=True`, strictly separated from real students)
    if include_demo_data:
        for s_idx, student_info in enumerate(DEMO_STUDENTS):
            demo_user = User.query.filter_by(email=student_info["email"]).first()
            if demo_user:
                continue
            demo_user = User(
                full_name=student_info["full_name"],
                email=student_info["email"],
                role="student",
                institution=student_info["institution"],
                experience_level=student_info["experience_level"],
                bio="Synthetic demonstration learner record for visualizing cross-framework analytics before live student testing.",
                is_demo=True,
                is_active=True,
            )
            demo_user.set_password("DemoOnly!2026")
            db.session.add(demo_user)
            db.session.flush()

            for fw_idx, (slug, (comp_count, total_hours, pre_pct, post_pct, diff_avg, exp_rating, fb_text)) in enumerate(student_info["stats"].items()):
                fw = fw_map[slug]
                fw_tasks = tasks_by_fw[slug]
                total_sec = int(total_hours * 3600)
                per_task_sec = total_sec // max(comp_count, 1)

                for t_idx in range(comp_count):
                    task = fw_tasks[t_idx]
                    day_offset = max(1, 22 - (s_idx * 2 + fw_idx * 2 + t_idx))
                    ts_start = utc_days_ago(day_offset, hour=10)
                    ts_end = ts_start + timedelta(seconds=per_task_sec)
                    rated_diff = max(1, min(5, round(diff_avg)))

                    db.session.add(
                        UserProgress(
                            user_id=demo_user.id,
                            framework_id=fw.id,
                            module_id=task.module_id,
                            task_id=task.id,
                            status="completed",
                            started_at=ts_start,
                            completed_at=ts_end,
                            time_spent_seconds=per_task_sec,
                            difficulty_rating=rated_diff,
                            submission_notes="Demonstration record: completed guided task steps and verified expected outcome.",
                            is_demo=True,
                        )
                    )
                    db.session.add(
                        LearningSession(
                            user_id=demo_user.id,
                            framework_id=fw.id,
                            module_id=task.module_id,
                            task_id=task.id,
                            started_at=ts_start,
                            last_heartbeat_at=ts_end,
                            ended_at=ts_end,
                            active_seconds=per_task_sec,
                            is_active=False,
                            status="completed",
                            is_demo=True,
                        )
                    )

                # Pre & Post attempts
                for a_type, pct, offset_days in [
                    ("pre", pre_pct, max(2, 24 - s_idx - fw_idx)),
                    ("post", post_pct, max(1, 14 - s_idx - fw_idx)),
                ]:
                    qs = questions_by_fw[slug][a_type]
                    correct_target = int(round((pct / 100.0) * len(qs)))
                    attempt = AssessmentAttempt(
                        user_id=demo_user.id,
                        framework_id=fw.id,
                        assessment_type=a_type,
                        attempt_number=1,
                        score=correct_target,
                        total_questions=len(qs),
                        percentage=round((correct_target / len(qs)) * 100.0, 1),
                        time_taken_seconds=240 + (fw_idx * 25),
                        submitted_at=utc_days_ago(offset_days, hour=14),
                        is_demo=True,
                    )
                    db.session.add(attempt)
                    db.session.flush()
                    for qi, q in enumerate(qs):
                        is_right = qi < correct_target
                        wrong_opt = next(
                            o for o in ("A", "B", "C", "D") if o != q.correct_option
                        )
                        db.session.add(
                            AssessmentAnswer(
                                attempt_id=attempt.id,
                                question_id=q.id,
                                selected_option=q.correct_option if is_right else wrong_opt,
                                is_correct=is_right,
                            )
                        )

                # Feedback entry
                db.session.add(
                    Feedback(
                        user_id=demo_user.id,
                        framework_id=fw.id,
                        overall_rating=exp_rating,
                        difficulty_rating=max(1, min(5, round(diff_avg))),
                        learning_experience=fb_text,
                        challenges_faced="Demonstration sample note: setup time and editor terminology required initial familiarization.",
                        suggestions="Include short interactive visual hints for beginner tasks.",
                        is_demo=True,
                        created_at=utc_days_ago(max(1, 10 - s_idx - fw_idx), hour=17),
                    )
                )
        print("  + Verified clearly labelled demonstration cohort (5 students, is_demo=True).")

    db.session.commit()
    print("Database seeding completed successfully!")


if __name__ == "__main__":
    app = create_app(os.getenv("FLASK_ENV", "development"))
    with app.app_context():
        db.create_all()
        seed_all(include_demo_data=True)
