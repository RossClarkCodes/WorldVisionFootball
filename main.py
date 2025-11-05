"""
World Vision Football Toss Tracker
================================

This application tracks the number of successful football tosses during an
activation event. When a participant throws a football through the target,
an operator presses the space bar to record the success. The application
responds with a celebratory “NICE THROW!” animation, updates the running
total of completed throws, and calculates the total donation amount based
on a configurable donation-per-throw value.

The program stores its state locally in a JSON file so that totals persist
across sessions. Configuration options such as the donation amount and
event title live in a separate JSON file, making it easy to adjust the
donation value without modifying the code. All assets are bundled locally
so the program can run without any internet connection.

Brand considerations
--------------------
World Vision’s corporate palette uses a vibrant orange and a deep blue
(extracted from the official logo).  The orange (#F2591C) is specified in
the brand color guidelines【795879027201414†L38-L45】, while the blue (#112233) was
sampled directly from the supplied logo asset.  Font guidance from the
World Vision Corporate Engagement Toolkit calls for Gill Sans for headings
and Lora for body text【821042213495727†L1142-L1164】; because those commercial fonts
are not installed on most systems, this program falls back on default
system fonts provided by Pygame.  You can substitute your own fonts by
placing TTF files in the `assets` folder and modifying the `load_font`
function accordingly.
"""

import json
import os
import re
import sys
import time
from typing import Tuple, Optional

import pygame

# Try to import video support
try:
    import cv2
    import numpy as np
    VIDEO_SUPPORT = True
except ImportError:
    VIDEO_SUPPORT = False
    print("Warning: opencv-python not installed. Video playback disabled. Install with: pip install opencv-python numpy")


def get_resource_path(relative_path: str) -> str:
    """Get the absolute path to a resource file.
    
    Works for both normal Python execution and PyInstaller bundled executables.
    For bundled resources (assets), uses sys._MEIPASS. For user data files,
    uses the directory where the executable or script is located.
    
    Args:
        relative_path: Path relative to the application root.
        
    Returns:
        Absolute path to the resource.
    """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        # Normal Python execution
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_path, relative_path)


def get_data_path(filename: str) -> str:
    """Get the path to a user data file (config.json, state.json).
    
    These files should be stored next to the executable/script, not in the bundle.
    
    Args:
        filename: Name of the data file.
        
    Returns:
        Absolute path to the data file.
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        base_path = os.path.dirname(sys.executable)
    else:
        # Running as script
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_path, filename)


def load_config(config_path: str) -> dict:
    """Load configuration from a JSON file.  If the file does not exist,
    a default configuration is created and saved.

    Args:
        config_path: Path to the JSON configuration file.

    Returns:
        A dictionary containing configuration values.
    """
    default_config = {
        "donation_per_throw": 10,
        "event_title": "Football Toss Challenge",
        # Default variable donation levels (in dollars)
        "donation_top": 10,
        "donation_middle": 5,
        "donation_bottom": 5,
    }
    if not os.path.exists(config_path):
        # Write default configuration
        with open(config_path, "w") as f:
            json.dump(default_config, f, indent=2)
        return default_config
    # Load existing configuration
    try:
        with open(config_path, "r") as f:
            data = json.load(f)
        # Ensure required keys exist
        for key, value in default_config.items():
            data.setdefault(key, value)
        return data
    except Exception:
        # If there is a problem reading the file, fall back to default
        return default_config


def load_state(state_path: str) -> dict:
    """Load persistent state from a JSON file.  If the file does not exist,
    initialise it with zero throws.

    Args:
        state_path: Path to the JSON state file.

    Returns:
        A dictionary representing the persistent state.
    """
    default_state = {
        "total_throws": 0,
        "total_misses": 0,
        "total_donation": 0,
        # Individual target stats
        "top_throws": 0,      # $10 throws
        "middle_throws": 0,    # $5 throws (middle)
        "bottom_throws": 0,    # $5 throws (bottom)
        # History of donation amounts for each recorded action; 0 denotes a miss
        # Format: {"amount": int, "target": str} where target is "top", "middle", "bottom", or "miss"
        "donation_history": []
    }
    if not os.path.exists(state_path):
        with open(state_path, "w") as f:
            json.dump(default_state, f, indent=2)
        return default_state
    try:
        with open(state_path, "r") as f:
            data = json.load(f)
        # Ensure required keys exist
        for key, value in default_state.items():
            data.setdefault(key, value)
        return data
    except Exception:
        return default_state


def save_state(state_path: str, state: dict) -> None:
    """Persist state to a JSON file.

    Args:
        state_path: Path to the JSON state file.
        state: The state dictionary to write.
    """
    try:
        with open(state_path, "w") as f:
            json.dump(state, f, indent=2)
    except Exception:
        # If we fail to write, silently ignore to avoid crashing during an event
        pass


class VideoPlayer:
    """MP4 video player for fullscreen overlay videos."""
    
    def __init__(self):
        self.cap = None
        self.video_path = None
        self.is_playing = False
        self.current_frame: Optional[pygame.Surface] = None
        self.video_width = 0
        self.video_height = 0
        self.video_fps = 30.0  # Original video FPS
        self.playback_speed = 1.0  # 1x speed (normal)
        self.start_time = 0.0
        self.fade_in_duration = 0.25  # 0.25 seconds for fade in (faster)
        self.fade_out_duration = 0.5  # 0.5 seconds for fade out (longer)
        self.video_duration = 0.0
        self.total_frames = 0
    
    def load_video(self, video_path: str) -> bool:
        """Load an MP4 video file.
        
        Args:
            video_path: Path to the MP4 file
            
        Returns:
            True if video loaded successfully
        """
        if not VIDEO_SUPPORT:
            return False
        
        if not os.path.exists(video_path):
            return False
        
        try:
            # Release any existing video
            if self.cap is not None:
                self.cap.release()
            
            self.cap = cv2.VideoCapture(video_path)
            if not self.cap.isOpened():
                return False
            
            self.video_path = video_path
            self.video_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.video_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.video_fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.video_duration = self.total_frames / self.video_fps if self.video_fps > 0 else 0
            return True
        except Exception as e:
            print(f"Error loading video {video_path}: {e}")
            return False
    
    def start(self) -> None:
        """Start playing the video from the beginning."""
        if self.cap is not None:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self.is_playing = True
            self.current_frame = None
            self.start_time = time.time()
    
    def update(self) -> bool:
        """Update the video frame at normal speed. Returns True if still playing."""
        if not self.is_playing or self.cap is None:
            return False
        
        # Calculate current position in video (normal speed)
        elapsed = time.time() - self.start_time
        video_time = elapsed * self.playback_speed
        
        # Check if video is finished
        if video_time >= self.video_duration:
            self.is_playing = False
            return False
        
        # Calculate which frame to show (normal speed)
        target_frame = int(video_time * self.video_fps)
        current_frame_pos = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
        
        # Seek to target frame if needed (for smooth playback)
        if abs(target_frame - current_frame_pos) > 1:  # Only seek if significantly off
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
        
        ret, frame = self.cap.read()
        if not ret:
            # Video finished
            self.is_playing = False
            return False
        
        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        # Convert numpy array to pygame surface
        frame_surface = pygame.surfarray.make_surface(frame_rgb.swapaxes(0, 1))
        self.current_frame = frame_surface
        return True
    
    def get_fade_alpha(self) -> int:
        """Calculate alpha for cross fade in/out. Returns 0-255."""
        if not self.is_playing:
            return 255
        
        elapsed = time.time() - self.start_time
        video_time = elapsed * self.playback_speed  # Account for playback speed
        
        # Fade in at the start (0.25 seconds - faster)
        if video_time < self.fade_in_duration:
            alpha = int(255 * (video_time / self.fade_in_duration))
            return min(255, max(0, alpha))
        
        # Fade out at the end (0.5 seconds - longer)
        time_remaining = self.video_duration - video_time
        if time_remaining < self.fade_out_duration:
            alpha = int(255 * (time_remaining / self.fade_out_duration))
            return min(255, max(0, alpha))
        
        # Fully opaque in the middle
        return 255
    
    def get_surface(self) -> Optional[pygame.Surface]:
        """Get the current video frame as a pygame surface with fade applied."""
        if self.current_frame is None:
            return None
        
        # Apply fade alpha
        alpha = self.get_fade_alpha()
        if alpha < 255:
            # Create a copy to apply alpha without modifying original
            faded_surface = self.current_frame.copy()
            faded_surface.set_alpha(alpha)
            return faded_surface
        
        return self.current_frame
    
    def stop(self) -> None:
        """Stop playing and release resources."""
        self.is_playing = False
        self.current_frame = None
        if self.cap is not None:
            self.cap.release()
            self.cap = None


class AnimationPlayer:
    """Simple PNG sequence animation player (fallback)."""
    
    def __init__(self):
        self.frames: list[pygame.Surface] = []
        self.fps = 30.0
        self.current_frame = 0
        self.is_playing = False
        self.start_time = 0.0
        self.total_frames = 0
    
    def load_sequence(self, folder_path: str, pattern_prefix: str) -> bool:
        """Load a PNG sequence from a folder matching the pattern.
        
        Args:
            folder_path: Path to folder containing PNG files
            pattern_prefix: Prefix to match (e.g., "NiceThrow_")
            
        Returns:
            True if sequence loaded successfully
        """
        if not os.path.isdir(folder_path):
            return False
        
        self.frames.clear()
        
        try:
            # Find all PNG files matching the pattern
            all_files = os.listdir(folder_path)
            pattern = pattern_prefix.lower()
            png_files = [f for f in all_files if f.lower().endswith('.png') and f.lower().startswith(pattern)]
            
            if not png_files:
                return False
            
            # Sort by frame number extracted from filename
            # Pattern: NiceThrow_[#####].png or NiceThrow_#####.png
            def extract_frame_number(filename):
                try:
                    # Try to find number in brackets: NiceThrow_[#####].png
                    bracket_match = re.search(r'\[(\d+)\]', filename)
                    if bracket_match:
                        return int(bracket_match.group(1))
                    # Otherwise extract number after underscore: NiceThrow_00003.png
                    if '_' in filename:
                        after_underscore = filename.split('_', 1)[1]
                        numbers = re.findall(r'\d+', after_underscore)
                        if numbers:
                            return int(numbers[0])
                    # Fallback: extract any number from filename
                    numbers = re.findall(r'\d+', filename)
                    if numbers:
                        return int(numbers[-1])
                    return 0
                except:
                    return 0
            
            # Sort by frame number
            png_files.sort(key=extract_frame_number)
            
            for png_file in png_files:
                png_path = os.path.join(folder_path, png_file)
                try:
                    frame = pygame.image.load(png_path).convert_alpha()
                    self.frames.append(frame)
                except Exception as e:
                    print(f"Error loading frame {png_file}: {e}")
                    continue
            
            self.total_frames = len(self.frames)
            return self.total_frames > 0
        except Exception as e:
            print(f"Error loading PNG sequence from {folder_path}: {e}")
            return False
    
    def start(self, fps: float = 30.0) -> None:
        """Start playing the animation."""
        self.current_frame = 0
        self.is_playing = True
        self.start_time = time.time()
        self.fps = fps
    
    def update(self) -> bool:
        """Update the animation frame. Returns True if still playing."""
        if not self.is_playing or not self.frames:
            return False
        
        elapsed = time.time() - self.start_time
        target_frame = int(elapsed * self.fps)
        
        if target_frame >= self.total_frames:
            self.is_playing = False
            return False
        
        self.current_frame = target_frame
        return True
    
    def get_surface(self) -> Optional[pygame.Surface]:
        """Get the current animation frame as a pygame surface."""
        if 0 <= self.current_frame < len(self.frames):
            return self.frames[self.current_frame]
        return None
    
    def stop(self) -> None:
        """Stop playing and release resources."""
        self.is_playing = False


def load_font(name: str, size: int) -> pygame.font.Font:
    """Load a font file from the assets directory or fall back to system font.

    Pygame allows loading fonts either from a TTF file or using system fonts.
    This helper attempts to load a font from the `assets/fonts` folder.  If
    the font file is not found, it falls back to a default system font.

    Args:
        name: The base file name of the font (e.g. "GillSans.ttf").
        size: The point size of the font.

    Returns:
        A `pygame.font.Font` object.
    """
    font_path = get_resource_path(os.path.join("assets", name))
    if os.path.exists(font_path):
        try:
            return pygame.font.Font(font_path, size)
        except Exception:
            pass
    # Fall back to default font
    return pygame.font.Font(None, size)


class TossTrackerApp:
    """Main application class handling display, events and state updates."""

    WINDOW_WIDTH = 1920
    WINDOW_HEIGHT = 1080

    # Define colour constants (RGB)
    COLOR_ORANGE: Tuple[int, int, int] = (242, 89, 28)
    COLOR_DARK_BLUE: Tuple[int, int, int] = (17, 34, 51)
    COLOR_LIGHT_GREY: Tuple[int, int, int] = (245, 245, 245)
    COLOR_WHITE: Tuple[int, int, int] = (255, 255, 255)

    def __init__(self, config_path: str, state_path: str) -> None:
        self.config_path = config_path
        self.state_path = state_path
        # Load configuration and state
        self.config = load_config(config_path)
        self.state = load_state(state_path)

        # Initialise pygame
        pygame.init()
        self.fullscreen = False
        self.screen = pygame.display.set_mode(
            (self.WINDOW_WIDTH, self.WINDOW_HEIGHT),
            pygame.RESIZABLE
        )
        pygame.display.set_caption("World Vision Toss Tracker")

        # Load assets
        self.logo = self._load_logo()

        # Fonts – use defaults or provide your own TTFs in assets/fonts
        # Large heading for event title
        self.title_font = load_font("GillSans.ttf", 72)
        # Score numbers (larger for more presence - 1.5x larger)
        self.score_font = load_font("GillSans.ttf", 270)  # 180 * 1.5 = 270
        # Labels and donation values
        self.label_font = load_font("GillSans.ttf", 48)
        # Message (“NICE THROW!”)
        self.message_font = load_font("GillSans-Bold.ttf", 96)
        # Instruction text
        self.instruction_font = load_font("GillSans.ttf", 24)

        # Animation state
        self.message_active = False
        self.message_start_time: float = 0.0
        self.message_duration: float = 2.0  # seconds
        self.message_text: str = ""
        self.use_animation = False  # Whether to use animation or text
        
        # Video player for MP4 videos (primary)
        self.video_player = VideoPlayer()
        # Animation player for PNG sequences (fallback)
        self.animation_player = AnimationPlayer()

        # Clock for frame timing
        self.clock = pygame.time.Clock()

        # Help overlay toggle
        self.show_help: bool = False
        # Stats overlay toggle
        self.show_stats: bool = False
        # Reset confirmation dialog
        self.show_reset_confirm: bool = False

    # ---------- UI helpers ----------
    def _draw_panel(self, rect: pygame.Rect, color: Tuple[int, int, int], alpha: int = 230, radius: int = 18) -> None:
        """Draw a rounded, semi-transparent panel."""
        panel_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        col = (*color, max(0, min(255, alpha)))
        pygame.draw.rect(panel_surface, col, panel_surface.get_rect(), border_radius=radius)
        self.screen.blit(panel_surface, rect)

    def _draw_dim_background(self, alpha: int = 140) -> None:
        """Draw a dimming overlay over the whole screen."""
        w, h = self.screen.get_size()
        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill((0, 0, 0, max(0, min(255, alpha))))
        self.screen.blit(dim, (0, 0))

    def _load_logo(self) -> pygame.Surface:
        """Load and scale the World Vision logo from the assets folder."""
        logo_path = get_resource_path(os.path.join("assets", "logo.png"))
        try:
            logo = pygame.image.load(logo_path).convert_alpha()
        except Exception as e:
            print(f"Failed to load logo: {e}")
            # Create a placeholder surface if logo fails to load
            logo = pygame.Surface((400, 100), pygame.SRCALPHA)
            logo.fill(self.COLOR_ORANGE)
        # Scale the logo to fit nicely at the top of the window
        max_logo_width = self.WINDOW_WIDTH * 0.5
        scale_factor = max_logo_width / logo.get_width()
        new_width = int(logo.get_width() * scale_factor)
        new_height = int(logo.get_height() * scale_factor)
        logo = pygame.transform.smoothscale(logo, (new_width, new_height))
        return logo

    @property
    def donation_per_throw(self) -> int:
        return int(self.config.get("donation_per_throw", 10))

    @property
    def total_throws(self) -> int:
        return int(self.state.get("total_throws", 0))


    @property
    def total_donation(self) -> int:
        return int(self.state.get("total_donation", 0))

    @property
    def total_misses(self) -> int:
        return int(self.state.get("total_misses", 0))
    
    @property
    def top_throws(self) -> int:
        return int(self.state.get("top_throws", 0))
    
    @property
    def middle_throws(self) -> int:
        return int(self.state.get("middle_throws", 0))
    
    @property
    def bottom_throws(self) -> int:
        return int(self.state.get("bottom_throws", 0))

    def _play_animation(self, animation_name: str, fallback_text: str, donation_amount: Optional[int] = None) -> None:
        """Try to load and play an MP4 video or PNG sequence animation, fallback to text.
        
        Args:
            animation_name: Name of animation (e.g., "NiceThrow", "NiceTry")
            fallback_text: Text to show if no animation found
            donation_amount: Donation amount to determine which video to play (10, 5, or None for miss)
        """
        # First, try to load MP4 video based on donation amount
        if VIDEO_SUPPORT and donation_amount is not None:
            # Map donation amounts to video files
            if donation_amount == 10:
                video_names = ["10_Dollar_Donation", "NiceThrow_10", "NiceThrow10", "nice_throw_10", "10_dollar", "10_Dollar"]
            elif donation_amount == 5:
                video_names = ["5_Dollar_Donation", "NiceThrow_5", "NiceThrow5", "nice_throw_5", "5_dollar", "5_Dollar"]
            else:
                video_names = []
        elif animation_name.lower() == "nicetry":
            video_names = ["NiceTry", "nice_try", "miss", "Nice_Try"]
        else:
            video_names = ["NiceThrow", "nice_throw"]
        
        # Try to find and load MP4 video
        for video_name in video_names:
            for ext in [".mp4", ".MP4"]:
                video_path = get_resource_path(os.path.join("assets", video_name + ext))
                if os.path.exists(video_path):
                    if self.video_player.load_video(video_path):
                        self.video_player.start()
                        self.message_active = True
                        self.message_start_time = time.time()
                        self.use_animation = True  # This flag enables video rendering
                        self.message_text = fallback_text
                        # Stop any PNG animation
                        if self.animation_player.is_playing:
                            self.animation_player.stop()
                        print(f"Video loaded and playing: {video_path}")  # Debug output
                        return
                    else:
                        print(f"Failed to load video: {video_path}")  # Debug output
        
        # Fallback to PNG sequence if no video found
        for anim_folder_name in ["Animations", "animations"]:
            animations_path = get_resource_path(os.path.join("assets", anim_folder_name))
            if os.path.isdir(animations_path):
                pattern_prefix = f"{animation_name}_"
                if self.animation_player.load_sequence(animations_path, pattern_prefix):
                    self.animation_player.start(fps=30.0)
                    self.message_active = True
                    self.message_start_time = time.time()
                    self.use_animation = True
                    self.message_text = fallback_text
                    if self.video_player.is_playing:
                        self.video_player.stop()
                    return
                
                # Try subdirectories
                try:
                    for subdir in os.listdir(animations_path):
                        subdir_path = os.path.join(animations_path, subdir)
                        if os.path.isdir(subdir_path):
                            if self.animation_player.load_sequence(subdir_path, pattern_prefix):
                                self.animation_player.start(fps=30.0)
                                self.message_active = True
                                self.message_start_time = time.time()
                                self.use_animation = True
                                self.message_text = fallback_text
                                if self.video_player.is_playing:
                                    self.video_player.stop()
                                return
                except Exception:
                    pass
        
        # Final fallback to text animation
        self.message_active = True
        self.message_start_time = time.time()
        self.use_animation = False
        self.message_text = fallback_text
        if self.animation_player.is_playing:
            self.animation_player.stop()
        if self.video_player.is_playing:
            self.video_player.stop()

    def _increment_with_amount(self, amount: int, target: str = "unknown", silent: bool = False) -> None:
        """Increment counters with a specific donation amount and target type.
        
        Args:
            amount: Donation amount (10, 5, etc.)
            target: Target type ("top", "middle", "bottom")
            silent: If True, don't play video/animation (quiet add)
        """
        self.state["total_throws"] = self.total_throws + 1
        self.state["total_donation"] = self.total_donation + int(amount)
        
        # Track individual target stats
        if target == "top":
            self.state["top_throws"] = self.top_throws + 1
        elif target == "middle":
            self.state["middle_throws"] = self.middle_throws + 1
        elif target == "bottom":
            self.state["bottom_throws"] = self.bottom_throws + 1
        
        # Update history with target info
        history = list(self.state.get("donation_history", []))
        history.append({"amount": int(amount), "target": target})
        self.state["donation_history"] = history
        
        save_state(self.state_path, self.state)
        
        # Only trigger animation if not silent
        if not silent:
            # Trigger animation (MP4 video preferred, PNG sequence fallback, text final fallback)
            self._play_animation("NiceThrow", "NICE THROW!", donation_amount=int(amount))

    def record_miss(self) -> None:
        """Record a miss (no donation) and save state."""
        self.state["total_misses"] = self.total_misses + 1
        history = list(self.state.get("donation_history", []))
        history.append({"amount": 0, "target": "miss"})  # Track miss with target type
        self.state["donation_history"] = history
        save_state(self.state_path, self.state)
        # Trigger animation (MP4 video preferred, PNG sequence fallback, text final fallback)
        self._play_animation("NiceTry", "NICE TRY!", donation_amount=None)

    def decrement_throws(self) -> None:
        """Undo the last recorded throw (if any) and save state."""
        history = list(self.state.get("donation_history", []))
        if len(history) > 0:
            last_entry = history.pop()
            self.state["donation_history"] = history
            
            # Handle both old format (int) and new format (dict)
            if isinstance(last_entry, dict):
                last_amount = last_entry.get("amount", 0)
                target = last_entry.get("target", "unknown")
            else:
                # Backward compatibility with old format
                last_amount = int(last_entry) if last_entry else 0
                target = "miss" if last_amount == 0 else "unknown"
            
            if last_amount == 0 or target == "miss":
                # Undo miss
                self.state["total_misses"] = max(0, self.total_misses - 1)
            else:
                # Undo successful throw
                self.state["total_throws"] = max(0, self.total_throws - 1)
                self.state["total_donation"] = max(0, self.total_donation - last_amount)
                
                # Update individual target stats
                if target == "top":
                    self.state["top_throws"] = max(0, self.top_throws - 1)
                elif target == "middle":
                    self.state["middle_throws"] = max(0, self.middle_throws - 1)
                elif target == "bottom":
                    self.state["bottom_throws"] = max(0, self.bottom_throws - 1)
            
            save_state(self.state_path, self.state)

    def toggle_fullscreen(self) -> None:
        """Toggle between windowed and fullscreen mode."""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            # Get the current display mode for fullscreen
            display_info = pygame.display.Info()
            self.screen = pygame.display.set_mode(
                (display_info.current_w, display_info.current_h),
                pygame.FULLSCREEN
            )
        else:
            # Return to windowed mode at 1920x1080
            self.screen = pygame.display.set_mode(
                (self.WINDOW_WIDTH, self.WINDOW_HEIGHT),
                pygame.RESIZABLE
            )

    def reset_all_data(self) -> None:
        """Hard reset - clear all data (throws, misses, donations, history)."""
        self.state = {
            "total_throws": 0,
            "total_misses": 0,
            "total_donation": 0,
            "top_throws": 0,
            "middle_throws": 0,
            "bottom_throws": 0,
            "donation_history": []
        }
        save_state(self.state_path, self.state)
        self.show_reset_confirm = False
        # Stop any active animations/videos
        if self.animation_player.is_playing:
            self.animation_player.stop()
        if self.video_player.is_playing:
            self.video_player.stop()
        self.message_active = False

    def run(self) -> None:
        """Main event loop."""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    # If reset confirmation is showing, only handle reset-related keys
                    if self.show_reset_confirm:
                        if event.key == pygame.K_y:
                            # Y key to confirm reset
                            self.reset_all_data()
                        elif event.key in (pygame.K_n, pygame.K_ESCAPE):
                            # N or ESC cancels reset confirmation
                            self.show_reset_confirm = False
                        # Ignore all other keys when confirmation is showing
                        continue
                    
                    # Normal key handling (only when reset confirmation is not showing)
                    # Get modifier keys
                    keys = pygame.key.get_pressed()
                    shift_pressed = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
                    
                    if event.key == pygame.K_SPACE or event.key == pygame.K_t:
                        # Top target (default $10) - with video
                        self._increment_with_amount(int(self.config.get("donation_top", 10)), "top", silent=False)
                    elif event.key == pygame.K_q:
                        # Top target (quiet) - no video
                        self._increment_with_amount(int(self.config.get("donation_top", 10)), "top", silent=True)
                    elif event.key == pygame.K_m:
                        # Miss
                        self.record_miss()
                    elif event.key == pygame.K_b:
                        # Bottom target ($5) - with video
                        self._increment_with_amount(int(self.config.get("donation_bottom", 5)), "bottom", silent=False)
                    elif event.key == pygame.K_v:
                        # Bottom target (quiet) - no video
                        self._increment_with_amount(int(self.config.get("donation_bottom", 5)), "bottom", silent=True)
                    elif event.key == pygame.K_1:
                        self._increment_with_amount(int(self.config.get("donation_top", 10)), "top", silent=False)
                    elif event.key == pygame.K_2:
                        self._increment_with_amount(int(self.config.get("donation_middle", 5)), "middle", silent=False)
                    elif event.key == pygame.K_3:
                        self._increment_with_amount(int(self.config.get("donation_bottom", 5)), "bottom", silent=False)
                    elif event.key == pygame.K_4:
                        # Middle target (quiet) - no video
                        self._increment_with_amount(int(self.config.get("donation_middle", 5)), "middle", silent=True)
                    elif event.key == pygame.K_s:
                        self.show_stats = not self.show_stats
                    elif event.key == pygame.K_u:
                        self.decrement_throws()
                    elif event.key == pygame.K_h:
                        self.show_help = not self.show_help
                    elif event.key == pygame.K_F11:
                        self.toggle_fullscreen()
                    elif event.key == pygame.K_r and (pygame.key.get_pressed()[pygame.K_LSHIFT] or pygame.key.get_pressed()[pygame.K_RSHIFT]):
                        # Shift+R to show reset confirmation
                        self.show_reset_confirm = True
                    elif event.key in (pygame.K_q, pygame.K_ESCAPE):
                        running = False

            # Draw the screen
            self._render()
            pygame.display.flip()
            # Cap at 60 frames per second for smooth video playback
            self.clock.tick(60)
        # Save state before exiting
        save_state(self.state_path, self.state)
        pygame.quit()
        sys.exit(0)

    def _render(self) -> None:
        """Render all visual elements to the screen."""
        # Get current screen dimensions (handles fullscreen)
        screen_width, screen_height = self.screen.get_size()
        
        # Fill background with a light grey for subtle contrast
        self.screen.fill(self.COLOR_LIGHT_GREY)

        # Draw event title at the top
        title_surface = self.title_font.render(
            self.config.get("event_title", "Event Title"), True, self.COLOR_DARK_BLUE
        )
        title_rect = title_surface.get_rect()
        title_rect.midtop = (screen_width // 2, 20)
        self.screen.blit(title_surface, title_rect)

        # Two-column layout like the reference: left = Total Donation, right = Completed Throws
        column_top = title_rect.bottom + 60
        column_gap = max(60, screen_width // 12)
        column_width = (screen_width - column_gap) // 2
        left_center_x = (column_width // 2)
        right_center_x = column_width + column_gap + (column_width // 2)
        # Offset both to be centered on the screen
        left_center_x += (screen_width - (column_width * 2 + column_gap)) // 2
        right_center_x += (screen_width - (column_width * 2 + column_gap)) // 2

        # Left column: Total Donation
        donation_amount = self.total_donation
        donation_str = f"${donation_amount:,}"
        donation_text = self.score_font.render(donation_str, True, self.COLOR_ORANGE)
        donation_label = self.label_font.render("Total Donations", True, self.COLOR_DARK_BLUE)
        donation_text_rect = donation_text.get_rect()
        donation_text_rect.midtop = (left_center_x, column_top)
        self.screen.blit(donation_text, donation_text_rect)
        donation_label_rect = donation_label.get_rect()
        donation_label_rect.midtop = (left_center_x, donation_text_rect.bottom + 14)
        self.screen.blit(donation_label, donation_label_rect)

        # Right column: Completed Throws
        throws_text = self.score_font.render(str(self.total_throws), True, self.COLOR_ORANGE)
        throws_label = self.label_font.render("Completed Throws", True, self.COLOR_DARK_BLUE)
        throws_text_rect = throws_text.get_rect()
        throws_text_rect.midtop = (right_center_x, column_top)
        self.screen.blit(throws_text, throws_text_rect)
        throws_label_rect = throws_label.get_rect()
        throws_label_rect.midtop = (right_center_x, throws_text_rect.bottom + 14)
        self.screen.blit(throws_label, throws_label_rect)

        # Help/Instructions (hidden by default, toggle with H). Render as modal overlay
        # Only dim if not showing reset confirmation (which has its own dim)
        if (self.show_help or getattr(self, 'show_stats', False)) and not self.show_reset_confirm:
            self._draw_dim_background(120)

        if self.show_help:
            lines = [
                "Controls",
                f"Top (T or 1): +${int(self.config.get('donation_top', 10))}",
                f"Top Quiet (Q): +${int(self.config.get('donation_top', 10))} (no video)",
                f"Middle (2): +${int(self.config.get('donation_middle', 5))}",
                f"Middle Quiet (4): +${int(self.config.get('donation_middle', 5))} (no video)",
                f"Bottom (B or 3): +${int(self.config.get('donation_bottom', 5))}",
                f"Bottom Quiet (V): +${int(self.config.get('donation_bottom', 5))} (no video)",
                "M: Miss (NICE TRY!)",
                "S: Toggle Stats • U: Undo",
                "F11: Fullscreen • Shift+R: Reset All",
                "H: Hide Help • ESC: Quit",
            ]
            panel_w = int(screen_width * 0.7)
            panel_h = int(self.instruction_font.get_height() * (len(lines) + 4) + 40)
            panel_rect = pygame.Rect(
                (screen_width - panel_w) // 2,
                max(title_rect.bottom + 20, (screen_height - panel_h) // 2),
                panel_w,
                panel_h,
            )
            self._draw_panel(panel_rect, self.COLOR_LIGHT_GREY, alpha=235, radius=16)
            # Title
            header = self.label_font.render(lines[0], True, self.COLOR_DARK_BLUE)
            header_rect = header.get_rect()
            header_rect.midtop = (panel_rect.centerx, panel_rect.top + 18)
            self.screen.blit(header, header_rect)
            # Items
            y = header_rect.bottom + 10
            for line in lines[1:]:
                txt = self.instruction_font.render(line, True, self.COLOR_DARK_BLUE)
                rect = txt.get_rect()
                rect.midtop = (panel_rect.centerx, y)
                self.screen.blit(txt, rect)
                y += self.instruction_font.get_height() + 6

        # Reset confirmation dialog (modal)
        if self.show_reset_confirm:
            self._draw_dim_background(180)
            confirm_lines = [
                "⚠️ RESET ALL DATA",
                "",
                "This will permanently delete:",
                f"  • {self.total_throws} completed throws",
                f"  • {self.total_misses} misses",
                f"  • ${self.total_donation:,} total donation",
                "",
                "This action CANNOT be undone!",
                "",
                "Press Y to confirm • Press N or ESC to cancel",
            ]
            panel_w = int(screen_width * 0.55)
            panel_h = int(self.instruction_font.get_height() * (len(confirm_lines) + 2) + 60)
            panel_rect = pygame.Rect(
                (screen_width - panel_w) // 2,
                (screen_height - panel_h) // 2,
                panel_w,
                panel_h,
            )
            self._draw_panel(panel_rect, self.COLOR_LIGHT_GREY, alpha=250, radius=20)
            # Header (warning style)
            header = self.label_font.render(confirm_lines[0], True, self.COLOR_ORANGE)
            header_rect = header.get_rect()
            header_rect.midtop = (panel_rect.centerx, panel_rect.top + 20)
            self.screen.blit(header, header_rect)
            # Items
            y = header_rect.bottom + 15
            for line in confirm_lines[1:]:
                if line:  # Skip empty lines but add spacing
                    color = self.COLOR_DARK_BLUE if not line.startswith("  •") else self.COLOR_DARK_BLUE
                    txt = self.instruction_font.render(line, True, color)
                    rect = txt.get_rect()
                    rect.midtop = (panel_rect.centerx, y)
                    self.screen.blit(txt, rect)
                y += self.instruction_font.get_height() + 6

        # Stats overlay (toggle with S) as modal
        if getattr(self, 'show_stats', False):
            stats_lines = [
                "Stats",
                f"Top: {self.top_throws}",
                f"Middle: {self.middle_throws}",
                f"Bottom: {self.bottom_throws}",
                f"Misses: {self.total_misses}",
                "",
                f"Total Hits: {self.total_throws}",
                f"Total Attempts: {self.total_throws + self.total_misses}",
                f"Total Donation: ${self.total_donation:,}",
            ]
            panel_w = int(screen_width * 0.6)
            panel_h = int(self.instruction_font.get_height() * (len(stats_lines) + 4) + 40)
            panel_rect = pygame.Rect(
                (screen_width - panel_w) // 2,
                max(title_rect.bottom + 20, (screen_height - panel_h) // 2),
                panel_w,
                panel_h,
            )
            self._draw_panel(panel_rect, self.COLOR_LIGHT_GREY, alpha=235, radius=16)
            # Header
            header = self.label_font.render(stats_lines[0], True, self.COLOR_DARK_BLUE)
            header_rect = header.get_rect()
            header_rect.midtop = (panel_rect.centerx, panel_rect.top + 18)
            self.screen.blit(header, header_rect)
            # Items
            y = header_rect.bottom + 10
            for line in stats_lines[1:]:
                txt = self.instruction_font.render(line, True, self.COLOR_DARK_BLUE)
                rect = txt.get_rect()
                rect.midtop = (panel_rect.centerx, y)
                self.screen.blit(txt, rect)
                y += self.instruction_font.get_height() + 8

        # Draw logo at the bottom center
        logo_rect = self.logo.get_rect()
        logo_scale = min(1.0, (screen_width * 0.5) / max(1, logo_rect.width))
        new_w = int(logo_rect.width * logo_scale)
        new_h = int(logo_rect.height * logo_scale)
        scaled_logo = pygame.transform.smoothscale(self.logo, (new_w, new_h))
        scaled_logo_rect = scaled_logo.get_rect()
        scaled_logo_rect.midbottom = (screen_width // 2, screen_height - 20)
        self.screen.blit(scaled_logo, scaled_logo_rect)

        # Draw the celebratory message/animation if active (PNG/text - NOT video)
        # Video is drawn LAST as fullscreen overlay
        # Skip PNG/text if video is playing
        if self.message_active and not (self.video_player.is_playing and self.use_animation):
            # Try PNG sequence animation (fallback)
            if self.use_animation and self.animation_player.is_playing:
                if self.animation_player.update():
                    anim_surface = self.animation_player.get_surface()
                    if anim_surface:
                        # Scale animation to fit nicely between title and columns
                        anim_w, anim_h = anim_surface.get_size()
                        max_width = int(screen_width * 0.9)
                        max_height = int((column_top - title_rect.bottom) * 0.85)
                        
                        scale = min(max_width / anim_w, max_height / anim_h, 1.0)
                        new_w = int(anim_w * scale)
                        new_h = int(anim_h * scale)
                        
                        if scale != 1.0:
                            anim_surface = pygame.transform.smoothscale(anim_surface, (new_w, new_h))
                        
                        # Center the animation between title and columns
                        anim_rect = anim_surface.get_rect()
                        center_y = (title_rect.bottom + column_top) // 2
                        anim_rect.center = (screen_width // 2, center_y)
                        self.screen.blit(anim_surface, anim_rect)
                else:
                    # Animation finished playing
                    self.message_active = False
                    self.animation_player.stop()
            else:
                # Fallback to text animation
                elapsed = time.time() - self.message_start_time
                if elapsed <= self.message_duration:
                    progress = elapsed / self.message_duration
                    # Ease out animation: start above screen, drop into center and fade out
                    start_y = -200
                    end_y = screen_height // 3
                    y = start_y + (end_y - start_y) * progress
                    # Compute alpha: fade in quickly, then fade out towards the end
                    if progress < 0.5:
                        alpha = int(255 * (progress / 0.5))
                    else:
                        alpha = int(255 * (1 - (progress - 0.5) / 0.5))
                    message_surface = self.message_font.render(
                        self.message_text or "NICE THROW!", True, self.COLOR_ORANGE
                    )
                    # Apply alpha transparency
                    message_surface.set_alpha(alpha)
                    message_rect = message_surface.get_rect()
                    # Place message between title and the columns
                    band_top = title_rect.bottom + 10
                    band_bottom = column_top - 10
                    clamped_y = max(band_top, min(int(y), band_bottom))
                    message_rect.center = (screen_width // 2, clamped_y)
                    self.screen.blit(message_surface, message_rect)
                else:
                    self.message_active = False
        
        # Draw MP4 video LAST as fullscreen overlay (so it covers everything)
        if self.message_active and self.use_animation and self.video_player.is_playing:
            if self.video_player.update():
                video_surface = self.video_player.get_surface()
                if video_surface:
                    # Fullscreen overlay - videos should be 1920x1080
                    # Scale to fit screen if needed
                    video_w, video_h = video_surface.get_size()
                    screen_w, screen_h = self.screen.get_size()
                    
                    if video_w != screen_w or video_h != screen_h:
                        # Scale video to fit screen
                        video_surface = pygame.transform.smoothscale(video_surface, (screen_w, screen_h))
                    
                    # Draw video fullscreen as overlay (LAST - covers everything)
                    self.screen.blit(video_surface, (0, 0))
            else:
                # Video finished playing
                self.message_active = False
                self.video_player.stop()


def main() -> None:
    # Determine file paths - use data path for config/state (created next to exe)
    config_path = get_data_path("config.json")
    state_path = get_data_path("state.json")
    app = TossTrackerApp(config_path, state_path)
    app.run()


if __name__ == "__main__":
    main()