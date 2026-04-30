""" * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * *
    * OSU sACN-to-LifxLAN                                                 *
    *                                                                     *
    * A program written in python, using pygame as a display engine,      *
    * and sACN and LifxLAN python libraries for communication.            *
    *                                                                     *
    * Written for The Ohio State Univeristy, Department of Theatre, Film, *
    * and Media Arts, by Eric Slezak, Lighting Studio Manager. ©2025      *
    *                                                                     *
    * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * *
    *                                                                     *    
    * Required libraries: colorsys, lifxlan, pygame, sacn, sys, time      *
    * Install in terminal using:                                          *
    *     python3 -m ensurepip --upgrade                                  *
    *     python3 -m pip insatll -- upgrade pip                           *
    *     python3 -m pip install lifxlan                                  *
    *     python3 -m pip install pygame                                   *
    *     python3 -m pip install sacn                                     *
    *                                                                     *
    * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * *
"""

### INITIALIZERS ###
# Imports and initizlie pygame.
import colorsys
from lifxlan import LifxLAN
from lifxlan import Light
import pygame
import sacn
import sys
pygame.init()

### HARD CODED LIGHTS AND CONTAINERS ###
# For testing, and use until importing save file implementation.
expected_lights = {"d0:73:d5:a0:cd:bf":(21,1),  # 1
                   "d0:73:d5:a0:ca:e2":(21,4),  # 2
                   "d0:73:d5:a1:08:32":(21,7),  # 3
                   "d0:73:d5:a0:fa:19":(21,10), # 4
                   "d0:73:d5:a0:cb:18":(21,13), # 5
                   "d0:73:d5:a0:f6:45":(21,16), # 6
                   "d0:73:d5:a0:f6:d2":(21,19), # 7
                   "d0:73:d5:a0:f8:11":(21,22), # 8
                   "d0:73:d5:a0:cd:31":(21,25), # 9
                   "d0:73:d5:a0:cb:34":(21,28), #10
                   }
matched_lights = [] # lights added here if discovered and in expected list
# add all expected macs, remove matched
missing_macs = list(expected_lights.keys())
# if lights are not matched to expected, add them here
unexpected_lights = []

# Annotate and define program-wide constants.
SCREEN_WIDTH: int = 600
SCREEN_HEIGHT: int = 800

BACKGROUND_COLOR: tuple = (50, 50, 50)
DEFAULT_TEXT_COLOR: tuple = (240, 220, 230)

DISPLAY_SPLASH_SCREEN = 0

DISPLAY_MAIN_SCREEN = 1


### HELPER METHODS ###
def StringToSurface(text_string: str = "",
                    text_color: tuple = DEFAULT_TEXT_COLOR,
                    font_name: str = "arial", font_size: int = 16,
                    font_bold: bool = False, font_underline: bool = False,
                    font_strikethrough: bool = False) -> pygame.Surface:
    """ Generates and returns a surface generated
        from the given text and optional attributes. """
    sys_font = pygame.font.SysFont(font_name, font_size, bold=font_bold)
    sys_font.set_underline(font_underline)
    sys_font.set_strikethrough(font_strikethrough)
    return sys_font.render(text_string, True, text_color)
        
### CLASSES ###
class SplashScreen(pygame.sprite.Sprite):
    """The image displayed on program start."""
    # Annotate class-level constants.
    LINE1: str = "Welcome to OSU-sACN-to-LifxLAN."
    LINE2: str = "Developed for The Ohio State University,"
    LINE3: str = "Department of Theatre, Film, and Media Arts,"
    LINE4: str = "by Eric Slezak, Lighting Studio Manager. ©2025"

    # Annotate object-level variables.
    _line1_surf: pygame.Surface
    _line2_surf: pygame.Surface
    _line3_surf: pygame.Surface
    _line4_surf: pygame.Surface
    image: pygame.Surface
    rect: pygame.rect

    def __init__(self) -> None:
        super().__init__()
        self._line1_surf = StringToSurface(SplashScreen.LINE1, font_size = 22,
                                           font_bold = True)
        self._line2_surf = StringToSurface(SplashScreen.LINE2, font_size = 22,
                                           font_bold = True)
        self._line3_surf = StringToSurface(SplashScreen.LINE3, font_size = 22,
                                           font_bold = True)
        self._line4_surf = StringToSurface(SplashScreen.LINE4, font_size = 22,
                                           font_bold = True)

        self.image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT),
                                    pygame.SRCALPHA)
        self.image.fill((0, 128, 255))
        self.image.blit(self._line1_surf, ((SCREEN_WIDTH / 2 -
                                            self._line1_surf.get_width()
                                            / 2), 250))
        self.image.blit(self._line2_surf, ((SCREEN_WIDTH / 2 -
                                            self._line2_surf.get_width()
                                            / 2), 275))
        self.image.blit(self._line3_surf, ((SCREEN_WIDTH / 2 -
                                            self._line3_surf.get_width()
                                            / 2), 300))
        self.image.blit(self._line4_surf, ((SCREEN_WIDTH / 2 -
                                            self._line4_surf.get_width()
                                            / 2), 325))


class MainScreen(pygame.sprite.Sprite):
    """ The Main Menu / Display for the program. """
    # Annotate and define class-level constants.
    TRANSMITTER_STOPPED = 0
    TRANSMITTER_STARTED = 1
    

    # Annotate object-level variables.
    _receiver: sacn.sACNreceiver
    _current_display: list # use first object [0] only
    _matched_lights: list[Light]
    _expected_lights: dict
    _unexpected_lights: list[Light]
    _missing_macs: list[str]
    _user_quit: list[bool]
    _fps: list[int]
    _current_page: int
    _show_more_pages: bool
    _universes_to_add: list[int]
    _universes_to_remove: list[int]
    _transmitter_status: int
    _transmitter_icon_intensity_list: list[int]
    _status_message: str
    _status_message_counter: int
    _invalid_input_message: str
    _row1_col_surf: pygame.Surface # Same for rows 2-15
    _main_menu_header: str
    _main_menu_sub_header: str
    _num_header: str
    _mac_addr_header: str
    _univ_header: str
    _dmx_header: str
    _col_header: str
    _cur_val_header: str
    _more_pages_footer: str
    _light_count_footer: str
    _controls_header: str
    _control_1_text: str # Same for controls 2-4
    _control_prompt_text: str
    _user_input: str
    _copyright_text: str
    _main_menu_header_surf: pygame.Surface
    _main_menu_sub_header_surf: pygame.Surface
    _num_header_footer_surf: pygame.Surface
    _mac_addr_header_surf: pygame.Surface
    _univ_header_surf: pygame.Surface
    _dmx_header_surf: pygame.Surface
    _col_header_surf: pygame.Surface
    _cur_val_header_surf: pygame.Surface
    _more_pages_footer_surf: pygame.Surface
    _light_count_footer_surf: pygame.Surface
    _controls_header_surf: pygame.Surface
    _copyright_surf: pygame.Surface
    _light_table_nums: list[str]
    _light_table_macs: list[str]
    _light_table_univs: list[str]
    _light_table_dmxs: list[str]
    _light_table_colors: list[tuple]
    _transmitter_status_surf: pygame.Surface
    _transmitter_status_icon_surf: pygame.Surface
    _status_message_surf: pygame.Surface
    _row1_num_surf: pygame.Surface # Same for rows 2-15
    _row1_mac_surf: pygame.Surface # Same for rows 2-15
    _row1_univ_surf: pygame.Surface # Same for rows 2-15
    _row1_dmx_surf: pygame.Surface # Same for rows 2-15
    _row1_red_surf: pygame.Surface # Same for rows 2-15
    _row1_green_surf: pygame.Surface # Same for rows 2-15
    _row1_blue_surf: pygame.Surface # Same for rows 2-15
    _control_1_surf: pygame.Surface # Same for controls 2-4
    _control_prompt_surf: pygame.Surface

    image: pygame.Surface
    rect: pygame.rect

    def __init__(self, receiver: sacn.sACNreceiver, current_display: int,
                 matched_lights: list[Light], expected_lights: dict,
                 unexpected_lights: list[Light], missing_macs: list[str],
                 user_quit: list[bool], fps: list[int]) -> None:
        super().__init__()
        # Link external receiver to internal _controls
        self._receiver = receiver
        self._current_display = current_display
        self._matched_lights = matched_lights
        self._expected_lights = expected_lights
        self._unexpected_lights = unexpected_lights
        self._missing_macs = missing_macs
        self._user_quit = user_quit
        self._fps = fps

        # Initialize Light Table page logic
        self._current_page = 1
        # Determine if there are more than 15 controllable lights present
        self._show_more_pages = False
        if len(self._matched_lights) > 15:
            self._show_more_pages = True

        # Gather a list of DMX Universes that will need to be read
        # by the receiver
        self._universes_to_add = []
        for each_light in self._matched_lights:
            if each_light.get_dmx_universe() not in self._universes_to_add:
                self._universes_to_add.append(each_light.get_dmx_universe())
                
        # Initialize variable for removing universes no longer in use
        self._universes_to_remove = []

        # Set up the Transmitter Status icon and label in the top left                
        self._transmitter_status = MainScreen.TRANSMITTER_STOPPED
        self._transmitter_status_text = "Transmitter Status: Stopped | FPS: 0"
        self.stop_lifx_transmitter()
        self._transmitter_icon_intensity_list = [255,255,255,255,
                                                 214,214,214,214,
                                                 173,173,173,173,
                                                 132,132,132,132,
                                                 91,91,91,91,50,50,50,50,
                                                 50,50,50,50,50,50,50,50,]

        # Set up the Status Message in top right
        self._status_message = ""
        self._status_message_counter = 0
        self._invalid_input_message = "Invalid input, please try again."

        # Initialize empty surfaces for Color swatches in Light Table
        self._row1_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row2_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row3_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row4_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row5_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row6_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row7_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row8_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row9_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row10_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row11_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row12_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row13_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row14_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)
        self._row15_col_surf = pygame.Surface((18,18), pygame.SRCALPHA)

        # Initialize Header / Footer text strings
        self._main_menu_header = "MAIN MENU"
        self._main_menu_sub_header = ("(ORDER MAY CHANGE, BASED ON INITIAL " +
                                      "DISCOVERY AND PATCHING)")
        self._num_header = "NUM"
        self._mac_addr_header = "MAC ADDRESS"
        self._univ_header = "UNIV"
        self._dmx_header = "DMX"
        self._col_header = "COLOR"
        self._cur_val_header = "CURRENT VALUES"
        self._more_pages_footer = "(MORE LIGHTS ON NEXT PAGE)"
        self._light_count_footer = ("?? Patched Lights -- ?? Unpatched Lights" +
                                    " -- ?? Missing Lights")
        self._controls_header = "CONTROLS"
        self._control_1_text = "1. Start Lifx Transmitter"
        self._control_2_text = "2. Next Page"
        self._control_3_text = ("3. Settings Menu " +
                                "(will stop Lifx Transmitter)")
        self._control_4_text = "4. Load, Save, and Quit Menu"
        self._control_prompt_text = ("Please select a control number, " +
                                "and press Enter: ")
        self._user_input = ""
        self._copyright_text = ("©2025 The Ohio State University, Department of " +
                           "Theatre, Film, and Media Arts & Eric Slezak")
        
        # Generate Header / Footer surfaces
        self._main_menu_header_surf = StringToSurface(self._main_menu_header,
                                                      font_size = 22,
                                                      font_bold = True,
                                                      font_underline = True)
        self._main_menu_sub_header_surf = StringToSurface(self._main_menu_sub_header,
                                                          font_size = 12)
        self._num_header_surf = StringToSurface(self._num_header,
                                                font_bold = True,
                                                font_underline = True)
        self._mac_addr_header_surf = StringToSurface(self._mac_addr_header,
                                                     font_bold = True,
                                                     font_underline = True)
        self._univ_header_surf = StringToSurface(self._univ_header,
                                                 font_bold = True,
                                                 font_underline = True)
        self._dmx_header_surf = StringToSurface(self._dmx_header,
                                                font_bold = True,
                                                font_underline = True)
        self._col_header_surf = StringToSurface(self._col_header,
                                                font_bold = True,
                                                font_underline = True)
        self._cur_val_header_surf = StringToSurface(self._cur_val_header,
                                                    font_bold = True,
                                                    font_underline = True)
        self._more_pages_footer_surf = StringToSurface(self._more_pages_footer,
                                                font_size = 12)
        self._controls_header_surf = StringToSurface(self._controls_header,
                                                     font_bold = True,
                                                     font_underline = True)
        self._copyright_surf = StringToSurface(self._copyright_text, font_size = 11)

        # Run method to initalize and zero-out the values within the Light Table
        self.zero_light_table_values()

        # Initialize the Sprite image for the Main Screen, for blitting
        self.image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT),
                                    pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft = (0,0))
        
        
    def stop_lifx_transmitter(self) -> None:
        """ Stop transmitting Lifx data. """
        self._transmitter_status = MainScreen.TRANSMITTER_STOPPED
        self._transmitter_status_text = "Transmitter Status: Stopped | FPS: 0"

    def start_lifx_transmitter(self) -> None:
        """ Start transmitting Lifx data. """
        self._transmitter_status = MainScreen.TRANSMITTER_STARTED
        self._transmitter_status_text = ("Transmitter Status: Running | FPS: " +
                                         str(self._fps[0]))


    def set_status_message(self, new_message: str = "",
                           new_timeout_frames: int = 0) -> None:
        """ Set the Status Message string, and frames to leave it displayed.
            Overwrites any existing message. """
        self._status_message = str(new_message)
        self._status_message_counter = new_timeout_frames
        

    def valid_key_pressed(self, event) -> None:
        """ Process given event (keypress).
            Currently only processes 0-9, Return, Backspace."""
        # Process numbers 0-9
        if pygame.K_0 <= event.key <= pygame.K_9:
            self._user_input += event.unicode
        elif event.key is pygame.K_BACKSPACE:
            if len(self._user_input) != 0:
                self._user_input = self._user_input[:-1]
        elif event.key is pygame.K_RETURN:
            if self._user_input == "1":
                self._user_input = ""
                self.execute_control_1()
            elif self._user_input == "2" and self._show_more_pages == True:
                self._user_input = ""
                self.execute_control_2()
## UNCOMMENT THIS WHEN SETTINGS MENU IMPLEMENTED   
##            elif self._user_input == "3":
##                self._user_input = ""
##                self.execute_control_3()
            elif self._user_input == "4":
                self._user_input = ""
                self.execute_control_4()
            else:
                self.set_status_message(self._invalid_input_message, 150)

    def execute_control_1(self) -> None:
        """ Execute the 1st Control. """
        if self._transmitter_status is MainScreen.TRANSMITTER_STOPPED:
            self.start_lifx_transmitter()
            self._control_1_text = "1. Stop Lifx Transmitter"
        elif self._transmitter_status is MainScreen.TRANSMITTER_STARTED:
            self.stop_lifx_transmitter()
            self._control_1_text = "1. Start Lifx Transmitter"

    def execute_control_2(self) -> None:
        """ Execute the 2nd Control. """
        pass

    def execute_control_3(self) -> None:
        """ Execute the 3rd Control. """
        pass

    def execute_control_4(self) -> None:
        """ Execute the 4th Control. """
        self._user_quit[0] = True

    def get_universes_to_add(self) -> list:
        """ Returns a list of the universes
            that we think need added to the receiver. """
        temp = self._universes_to_add.copy()
        self._universes_to_add = []  # Empty the variable
        return temp # return the old values of universes to add

    def get_universes_to_remove(self) -> list:
        """ Returns a list of the universes
            that we think need removed from the receiver. """
        temp = self._universes_to_remove.copy()
        self._universes_to_remove = []  # Empty the variable
        return temp # return the old values of universes to add
    
    def input_light_to_light_table(self, light_to_input, position: int) -> None:
        """ Input values of given light into Light Table and given index. """
        self._light_table_macs[position] = light_to_input.get_mac_addr()
        self._light_table_univs[position] = str(light_to_input.get_dmx_universe())
        self._light_table_dmxs[position] = str(light_to_input.get_dmx_start())
        self._light_table_colors[position] = light_to_input.get_rgb_8b()


    def packet_received(self, incoming_packet) -> None:
        """ Process a received DMX packet, store RGB values. """
        for each_light in self._matched_lights:
            # Check if each light needs the universe of this packet
            if each_light.get_dmx_universe() == incoming_packet.universe:
                # Update the incoming RGB values (start - 1 for base-0 index)
                each_light.store_color((incoming_packet.dmxData[each_light.get_dmx_start() - 1],
                                        incoming_packet.dmxData[each_light.get_dmx_start()],
                                        incoming_packet.dmxData[each_light.get_dmx_start() + 1]))
##                # If Lifx Transmitter enabled, Tell each light to send its values to using Lifx API
##                if self._transmitter_status == MainScreen.TRANSMITTER_STARTED:
##                    each_light.send_color_if_needed()

    def update_lights_this_frame(self) -> None:
        """ If Lifx Transmitter is enabled, tell all lights it's a new frame
            and they should update over Lifx if needed, they are responsible
            for checking. """
        if self._transmitter_status == MainScreen.TRANSMITTER_STARTED:
            for each_light in self._matched_lights:
                each_light.send_color_if_needed()


    def zero_light_table_values(self) -> None:
        """Zero out all values on the light table for updating."""
        self._light_table_nums = ["1.", "2.", "3.", "4.", "5.", "6.", "7.",
                                  "8.", "9.", "10.", "11.", "12.", "13.",
                                  "14.", "15."]
        self._light_table_macs = ["", "", "", "", "", "", "", "", "", "",
                                  "", "", "", "", ""]
        self._light_table_univs = ["", "", "", "", "", "", "", "", "", "",
                                   "", "", "", "", ""]
        self._light_table_dmxs = ["", "", "", "", "", "", "", "", "", "",
                                  "", "", "", "", ""]
        self._light_table_colors = [BACKGROUND_COLOR, BACKGROUND_COLOR,
                                    BACKGROUND_COLOR, BACKGROUND_COLOR,
                                    BACKGROUND_COLOR, BACKGROUND_COLOR,
                                    BACKGROUND_COLOR, BACKGROUND_COLOR,
                                    BACKGROUND_COLOR, BACKGROUND_COLOR,
                                    BACKGROUND_COLOR, BACKGROUND_COLOR,
                                    BACKGROUND_COLOR, BACKGROUND_COLOR,
                                    BACKGROUND_COLOR]


    def update(self) -> None:
        """Updates the image with the current information."""
        ### UPDATES ###
        # Update Receiver Status Surface
        self._transmitter_status_surf = (
            StringToSurface(self._transmitter_status_text))

        # Update Receiver Status Icon
        self._transmitter_status_icon_surf = pygame.Surface((18, 18), pygame.SRCALPHA)
        if self._transmitter_status is MainScreen.TRANSMITTER_STARTED:
            # Move first value of intensity list to the end, animates the circle
            self._transmitter_icon_intensity_list.append(self._transmitter_icon_intensity_list.pop(0))
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (0, self._transmitter_icon_intensity_list[0], 0), (12,2), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (0, self._transmitter_icon_intensity_list[4], 0), (7,2), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (0, self._transmitter_icon_intensity_list[8], 0), (3,6), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (0, self._transmitter_icon_intensity_list[12], 0), (3,11), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (0, self._transmitter_icon_intensity_list[16], 0), (7,15), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (0, self._transmitter_icon_intensity_list[20], 0), (12,15), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (0, self._transmitter_icon_intensity_list[24], 0), (16,11), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (0, self._transmitter_icon_intensity_list[28], 0), (16,6), 2)
        elif self._transmitter_status is MainScreen.TRANSMITTER_STOPPED:
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (150, 20, 20), (12,2), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (150, 20, 20), (7,2), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (150, 20, 20), (3,6), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (150, 20, 20), (3,11), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (150, 20, 0), (7,15), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (150, 20, 0), (12,15), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (150, 20, 0), (16,11), 2)
            pygame.draw.circle(self._transmitter_status_icon_surf,
                               (150, 20, 0), (16,6), 2)

        # Update Status Message Surface, Empty if Counter is 0
        if self._status_message_counter > 0:
            self._status_message_counter -= 1
        elif self._status_message_counter == 0:
            self._status_message = ""
        self._status_message_surf = StringToSurface(self._status_message)

        # Update Light Table Values
        self.zero_light_table_values()

        for i in range((self._current_page - 1) * 15,
                       min(len(self._matched_lights),
                           (self._current_page * 15 + 1))):
            self.input_light_to_light_table(self._matched_lights[i], i)
            

        # Update Light Table Surfaces
        self._row1_num_surf = StringToSurface(self._light_table_nums[0])
        self._row1_mac_surf = StringToSurface(self._light_table_macs[0])
        self._row1_univ_surf = StringToSurface(self._light_table_univs[0])
        self._row1_dmx_surf = StringToSurface(self._light_table_dmxs[0])
        pygame.draw.circle(self._row1_col_surf, self._light_table_colors[0],
                           (9,9), 8)
        self._row1_red_surf = StringToSurface(str(self._light_table_colors[0][0]))
        self._row1_green_surf = StringToSurface(str(self._light_table_colors[0][1]))
        self._row1_blue_surf = StringToSurface(str(self._light_table_colors[0][2]))

        self._row2_num_surf = StringToSurface(self._light_table_nums[1])
        self._row2_mac_surf = StringToSurface(self._light_table_macs[1])
        self._row2_univ_surf = StringToSurface(self._light_table_univs[1])
        self._row2_dmx_surf = StringToSurface(self._light_table_dmxs[1])
        pygame.draw.circle(self._row2_col_surf, self._light_table_colors[1],
                           (9,9), 8)
        self._row2_red_surf = StringToSurface(str(self._light_table_colors[1][0]))
        self._row2_green_surf = StringToSurface(str(self._light_table_colors[1][1]))
        self._row2_blue_surf = StringToSurface(str(self._light_table_colors[1][2]))

        self._row3_num_surf = StringToSurface(self._light_table_nums[2])
        self._row3_mac_surf = StringToSurface(self._light_table_macs[2])
        self._row3_univ_surf = StringToSurface(self._light_table_univs[2])
        self._row3_dmx_surf = StringToSurface(self._light_table_dmxs[2])
        pygame.draw.circle(self._row3_col_surf, self._light_table_colors[2],
                           (9,9), 8)
        self._row3_red_surf = StringToSurface(str(self._light_table_colors[2][0]))
        self._row3_green_surf = StringToSurface(str(self._light_table_colors[2][1]))
        self._row3_blue_surf = StringToSurface(str(self._light_table_colors[2][2]))

        self._row4_num_surf = StringToSurface(self._light_table_nums[3])
        self._row4_mac_surf = StringToSurface(self._light_table_macs[3])
        self._row4_univ_surf = StringToSurface(self._light_table_univs[3])
        self._row4_dmx_surf = StringToSurface(self._light_table_dmxs[3])
        pygame.draw.circle(self._row4_col_surf, self._light_table_colors[3],
                           (9,9), 8)
        self._row4_red_surf = StringToSurface(str(self._light_table_colors[3][0]))
        self._row4_green_surf = StringToSurface(str(self._light_table_colors[3][1]))
        self._row4_blue_surf = StringToSurface(str(self._light_table_colors[3][2]))

        self._row5_num_surf = StringToSurface(self._light_table_nums[4])
        self._row5_mac_surf = StringToSurface(self._light_table_macs[4])
        self._row5_univ_surf = StringToSurface(self._light_table_univs[4])
        self._row5_dmx_surf = StringToSurface(self._light_table_dmxs[4])
        pygame.draw.circle(self._row5_col_surf, self._light_table_colors[4],
                           (9,9), 8)
        self._row5_red_surf = StringToSurface(str(self._light_table_colors[4][0]))
        self._row5_green_surf = StringToSurface(str(self._light_table_colors[4][1]))
        self._row5_blue_surf = StringToSurface(str(self._light_table_colors[4][2]))

        self._row6_num_surf = StringToSurface(self._light_table_nums[5])
        self._row6_mac_surf = StringToSurface(self._light_table_macs[5])
        self._row6_univ_surf = StringToSurface(self._light_table_univs[5])
        self._row6_dmx_surf = StringToSurface(self._light_table_dmxs[5])
        pygame.draw.circle(self._row6_col_surf, self._light_table_colors[5],
                           (9,9), 8)
        self._row6_red_surf = StringToSurface(str(self._light_table_colors[5][0]))
        self._row6_green_surf = StringToSurface(str(self._light_table_colors[5][1]))
        self._row6_blue_surf = StringToSurface(str(self._light_table_colors[5][2]))

        self._row7_num_surf = StringToSurface(self._light_table_nums[6])
        self._row7_mac_surf = StringToSurface(self._light_table_macs[6])
        self._row7_univ_surf = StringToSurface(self._light_table_univs[6])
        self._row7_dmx_surf = StringToSurface(self._light_table_dmxs[6])
        pygame.draw.circle(self._row7_col_surf, self._light_table_colors[6],
                           (9,9), 8)
        self._row7_red_surf = StringToSurface(str(self._light_table_colors[6][0]))
        self._row7_green_surf = StringToSurface(str(self._light_table_colors[6][1]))
        self._row7_blue_surf = StringToSurface(str(self._light_table_colors[6][2]))

        self._row8_num_surf = StringToSurface(self._light_table_nums[7])
        self._row8_mac_surf = StringToSurface(self._light_table_macs[7])
        self._row8_univ_surf = StringToSurface(self._light_table_univs[7])
        self._row8_dmx_surf = StringToSurface(self._light_table_dmxs[7])
        pygame.draw.circle(self._row8_col_surf, self._light_table_colors[7],
                           (9,9), 8)
        self._row8_red_surf = StringToSurface(str(self._light_table_colors[7][0]))
        self._row8_green_surf = StringToSurface(str(self._light_table_colors[7][1]))
        self._row8_blue_surf = StringToSurface(str(self._light_table_colors[7][2]))

        self._row9_num_surf = StringToSurface(self._light_table_nums[8])
        self._row9_mac_surf = StringToSurface(self._light_table_macs[8])
        self._row9_univ_surf = StringToSurface(self._light_table_univs[8])
        self._row9_dmx_surf = StringToSurface(self._light_table_dmxs[8])
        pygame.draw.circle(self._row9_col_surf, self._light_table_colors[8],
                           (9,9), 8)
        self._row9_red_surf = StringToSurface(str(self._light_table_colors[8][0]))
        self._row9_green_surf = StringToSurface(str(self._light_table_colors[8][1]))
        self._row9_blue_surf = StringToSurface(str(self._light_table_colors[8][2]))

        self._row10_num_surf = StringToSurface(self._light_table_nums[9])
        self._row10_mac_surf = StringToSurface(self._light_table_macs[9])
        self._row10_univ_surf = StringToSurface(self._light_table_univs[9])
        self._row10_dmx_surf = StringToSurface(self._light_table_dmxs[9])
        pygame.draw.circle(self._row10_col_surf, self._light_table_colors[9],
                           (9,9), 8)
        self._row10_red_surf = StringToSurface(str(self._light_table_colors[9][0]))
        self._row10_green_surf = StringToSurface(str(self._light_table_colors[9][1]))
        self._row10_blue_surf = StringToSurface(str(self._light_table_colors[9][2]))

        self._row11_num_surf = StringToSurface(self._light_table_nums[10])
        self._row11_mac_surf = StringToSurface(self._light_table_macs[10])
        self._row11_univ_surf = StringToSurface(self._light_table_univs[10])
        self._row11_dmx_surf = StringToSurface(self._light_table_dmxs[10])
        pygame.draw.circle(self._row11_col_surf, self._light_table_colors[10],
                           (9,9), 8)
        self._row11_red_surf = StringToSurface(str(self._light_table_colors[10][0]))
        self._row11_green_surf = StringToSurface(str(self._light_table_colors[10][1]))
        self._row11_blue_surf = StringToSurface(str(self._light_table_colors[10][2]))

        self._row12_num_surf = StringToSurface(self._light_table_nums[11])
        self._row12_mac_surf = StringToSurface(self._light_table_macs[11])
        self._row12_univ_surf = StringToSurface(self._light_table_univs[11])
        self._row12_dmx_surf = StringToSurface(self._light_table_dmxs[11])
        pygame.draw.circle(self._row12_col_surf, self._light_table_colors[11],
                           (9,9), 8)
        self._row12_red_surf = StringToSurface(str(self._light_table_colors[11][0]))
        self._row12_green_surf = StringToSurface(str(self._light_table_colors[11][1]))
        self._row12_blue_surf = StringToSurface(str(self._light_table_colors[11][2]))

        self._row13_num_surf = StringToSurface(self._light_table_nums[12])
        self._row13_mac_surf = StringToSurface(self._light_table_macs[12])
        self._row13_univ_surf = StringToSurface(self._light_table_univs[12])
        self._row13_dmx_surf = StringToSurface(self._light_table_dmxs[12])
        pygame.draw.circle(self._row13_col_surf, self._light_table_colors[12],
                           (9,9), 8)
        self._row13_red_surf = StringToSurface(str(self._light_table_colors[12][0]))
        self._row13_green_surf = StringToSurface(str(self._light_table_colors[12][1]))
        self._row13_blue_surf = StringToSurface(str(self._light_table_colors[12][2]))

        self._row14_num_surf = StringToSurface(self._light_table_nums[13])
        self._row14_mac_surf = StringToSurface(self._light_table_macs[13])
        self._row14_univ_surf = StringToSurface(self._light_table_univs[13])
        self._row14_dmx_surf = StringToSurface(self._light_table_dmxs[13])
        pygame.draw.circle(self._row14_col_surf, self._light_table_colors[13],
                           (9,9), 8)
        self._row14_red_surf = StringToSurface(str(self._light_table_colors[13][0]))
        self._row14_green_surf = StringToSurface(str(self._light_table_colors[13][1]))
        self._row14_blue_surf = StringToSurface(str(self._light_table_colors[13][2]))

        self._row15_num_surf = StringToSurface(self._light_table_nums[14])
        self._row15_mac_surf = StringToSurface(self._light_table_macs[14])
        self._row15_univ_surf = StringToSurface(self._light_table_univs[14])
        self._row15_dmx_surf = StringToSurface(self._light_table_dmxs[14])
        pygame.draw.circle(self._row15_col_surf, self._light_table_colors[14],
                           (9,9), 8)
        self._row15_red_surf = StringToSurface(str(self._light_table_colors[14][0]))
        self._row15_green_surf = StringToSurface(str(self._light_table_colors[14][1]))
        self._row15_blue_surf = StringToSurface(str(self._light_table_colors[14][2]))


        # Update Light Count Footer
        self._light_count_footer = (str(len(self._matched_lights)) +
                                    " Patched Lights -- " +
                                    str(len(self._unexpected_lights)) +
                                    " Unpatched Lights -- " +
                                    str(len(self._missing_macs)) +
                                    " Missing Lights")

        # Update Light Count Footer Surf
        self._light_count_footer_surf = StringToSurface(self._light_count_footer,
                                                        text_color = (200,20,20),
                                                        font_bold = True,
                                                        font_size = 14)

        # Update Controls
        self._control_1_surf = StringToSurface(self._control_1_text,
                                               font_bold = True)
        self._control_2_surf = StringToSurface(self._control_2_text,
                                               font_bold = True,
                                               font_strikethrough = not self._show_more_pages)
        self._control_3_surf = StringToSurface(self._control_3_text,
                                               font_bold = True,
                                               font_strikethrough = True)
        self._control_4_surf = StringToSurface(self._control_4_text,
                                               font_bold = True)
        self._control_prompt_surf = StringToSurface((self._control_prompt_text +
                                                     self._user_input),
                                                    font_bold = True)


        ### BLITTING TO MAIN IMAGE ###
        # Blit updated Status/Header Surfaces
        self.image.fill(BACKGROUND_COLOR)
        self.image.blit(self._transmitter_status_icon_surf, (5,5))
        self.image.blit(self._transmitter_status_surf, (26,4))
        self.image.blit(self._status_message_surf,
                        ((SCREEN_WIDTH - 5 -
                          self._status_message_surf.get_width()), 4))
        self.image.blit(self._main_menu_header_surf,
                        ((SCREEN_WIDTH / 2 -
                          self._main_menu_header_surf.get_width() / 2), 40))
        self.image.blit(self._main_menu_sub_header_surf,
                        ((SCREEN_WIDTH / 2 -
                          self._main_menu_sub_header_surf.get_width() / 2), 70))
        self.image.blit(self._num_header_surf,
                        (30, 100))
        self.image.blit(self._mac_addr_header_surf,
                        (88, 100))
        self.image.blit(self._univ_header_surf,
                        (230, 100))
        self.image.blit(self._dmx_header_surf,
                        (280, 100))
        self.image.blit(self._col_header_surf,
                        (335, 100))
        self.image.blit(self._cur_val_header_surf,
                        (415, 100))

        # Blit Updated Light Table Surfaces
        # 1
        self.image.blit(self._row1_mac_surf,
                        (149 - self._row1_mac_surf.get_width() / 2, 125))
        self.image.blit(self._row1_univ_surf,
                        (249 - self._row1_univ_surf.get_width() / 2, 125))
        self.image.blit(self._row1_dmx_surf,
                        (298 - self._row1_dmx_surf.get_width() / 2, 125))
        self.image.blit(self._row1_col_surf,
                        (364 - self._row1_col_surf.get_width() / 2, 125))
        if self._light_table_macs[0] != "":
            self.image.blit(self._row1_num_surf,
                            (50 - self._row1_num_surf.get_width() / 2, 125))
            self.image.blit(self._row1_red_surf,
                            (440 - self._row1_red_surf.get_width() / 2, 125))
            self.image.blit(self._row1_green_surf,
                            (490 - self._row1_green_surf.get_width() / 2, 125))
            self.image.blit(self._row1_blue_surf,
                            (540 - self._row1_blue_surf.get_width() / 2, 125))
        # 2
        self.image.blit(self._row2_mac_surf,
                        (149 - self._row2_mac_surf.get_width() / 2, 150))
        self.image.blit(self._row2_univ_surf,
                        (249 - self._row2_univ_surf.get_width() / 2, 150))
        self.image.blit(self._row2_dmx_surf,
                        (298 - self._row2_dmx_surf.get_width() / 2, 150))
        self.image.blit(self._row2_col_surf,
                        (364 - self._row2_col_surf.get_width() / 2, 150))
        if self._light_table_macs[1] != "":
            self.image.blit(self._row2_num_surf,
                        (50 - self._row2_num_surf.get_width() / 2, 150))
            self.image.blit(self._row2_red_surf,
                            (440 - self._row2_red_surf.get_width() / 2, 150))
            self.image.blit(self._row2_green_surf,
                            (490 - self._row2_green_surf.get_width() / 2, 150))
            self.image.blit(self._row2_blue_surf,
                            (540 - self._row2_blue_surf.get_width() / 2, 150))
        # 3
        self.image.blit(self._row3_mac_surf,
                        (149 - self._row3_mac_surf.get_width() / 2, 175))
        self.image.blit(self._row3_univ_surf,
                        (249 - self._row3_univ_surf.get_width() / 2, 175))
        self.image.blit(self._row3_dmx_surf,
                        (298 - self._row3_dmx_surf.get_width() / 2, 175))
        self.image.blit(self._row3_col_surf,
                        (364 - self._row3_col_surf.get_width() / 2, 175))
        if self._light_table_macs[2] != "":
            self.image.blit(self._row3_num_surf,
                            (50 - self._row3_num_surf.get_width() / 2, 175))
            self.image.blit(self._row3_red_surf,
                            (440 - self._row3_red_surf.get_width() / 2, 175))
            self.image.blit(self._row3_green_surf,
                            (490 - self._row3_green_surf.get_width() / 2, 175))
            self.image.blit(self._row3_blue_surf,
                            (540 - self._row3_blue_surf.get_width() / 2, 175))
        # 4
        self.image.blit(self._row4_mac_surf,
                        (149 - self._row4_mac_surf.get_width() / 2, 200))
        self.image.blit(self._row4_univ_surf,
                        (249 - self._row4_univ_surf.get_width() / 2, 200))
        self.image.blit(self._row4_dmx_surf,
                        (298 - self._row4_dmx_surf.get_width() / 2, 200))
        self.image.blit(self._row4_col_surf,
                        (364 - self._row4_col_surf.get_width() / 2, 200))
        if self._light_table_macs[3] != "":
            self.image.blit(self._row4_num_surf,
                            (50 - self._row4_num_surf.get_width() / 2, 200))
            self.image.blit(self._row4_red_surf,
                            (440 - self._row4_red_surf.get_width() / 2, 200))
            self.image.blit(self._row4_green_surf,
                            (490 - self._row4_green_surf.get_width() / 2, 200))
            self.image.blit(self._row4_blue_surf,
                            (540 - self._row4_blue_surf.get_width() / 2, 200))
        # 5
        self.image.blit(self._row5_mac_surf,
                        (149 - self._row5_mac_surf.get_width() / 2, 225))
        self.image.blit(self._row5_univ_surf,
                        (249 - self._row5_univ_surf.get_width() / 2, 225))
        self.image.blit(self._row5_dmx_surf,
                        (298 - self._row5_dmx_surf.get_width() / 2, 225))
        self.image.blit(self._row5_col_surf,
                        (364 - self._row5_col_surf.get_width() / 2, 225))
        if self._light_table_macs[4] != "":
            self.image.blit(self._row5_num_surf,
                            (50 - self._row5_num_surf.get_width() / 2, 225))
            self.image.blit(self._row5_red_surf,
                            (440 - self._row5_red_surf.get_width() / 2, 225))
            self.image.blit(self._row5_green_surf,
                            (490 - self._row5_green_surf.get_width() / 2, 225))
            self.image.blit(self._row5_blue_surf,
                            (540 - self._row5_blue_surf.get_width() / 2, 225))
        # 6
        self.image.blit(self._row6_mac_surf,
                        (149 - self._row6_mac_surf.get_width() / 2, 250))
        self.image.blit(self._row6_univ_surf,
                        (249 - self._row6_univ_surf.get_width() / 2, 250))
        self.image.blit(self._row6_dmx_surf,
                        (298 - self._row6_dmx_surf.get_width() / 2, 250))
        self.image.blit(self._row6_col_surf,
                        (364 - self._row6_col_surf.get_width() / 2, 250))
        if self._light_table_macs[5] != "":
            self.image.blit(self._row6_num_surf,
                            (50 - self._row6_num_surf.get_width() / 2, 250))
            self.image.blit(self._row6_red_surf,
                            (440 - self._row6_red_surf.get_width() / 2, 250))
            self.image.blit(self._row6_green_surf,
                            (490 - self._row6_green_surf.get_width() / 2, 250))
            self.image.blit(self._row6_blue_surf,
                            (540 - self._row6_blue_surf.get_width() / 2, 250))
        # 7
        self.image.blit(self._row7_mac_surf,
                        (149 - self._row7_mac_surf.get_width() / 2, 275))
        self.image.blit(self._row7_univ_surf,
                        (249 - self._row7_univ_surf.get_width() / 2, 275))
        self.image.blit(self._row7_dmx_surf,
                        (298 - self._row7_dmx_surf.get_width() / 2, 275))
        self.image.blit(self._row7_col_surf,
                        (364 - self._row7_col_surf.get_width() / 2, 275))
        if self._light_table_macs[6] != "":
            self.image.blit(self._row7_num_surf,
                            (50 - self._row7_num_surf.get_width() / 2, 275))
            self.image.blit(self._row7_red_surf,
                            (440 - self._row7_red_surf.get_width() / 2, 275))
            self.image.blit(self._row7_green_surf,
                            (490 - self._row7_green_surf.get_width() / 2, 275))
            self.image.blit(self._row7_blue_surf,
                            (540 - self._row7_blue_surf.get_width() / 2, 275))
        # 8
        self.image.blit(self._row8_mac_surf,
                        (149 - self._row8_mac_surf.get_width() / 2, 300))
        self.image.blit(self._row8_univ_surf,
                        (249 - self._row8_univ_surf.get_width() / 2, 300))
        self.image.blit(self._row8_dmx_surf,
                        (298 - self._row8_dmx_surf.get_width() / 2, 300))
        self.image.blit(self._row8_col_surf,
                        (364 - self._row8_col_surf.get_width() / 2, 300))
        if self._light_table_macs[7] != "":
            self.image.blit(self._row8_num_surf,
                            (50 - self._row8_num_surf.get_width() / 2, 300))
            self.image.blit(self._row8_red_surf,
                            (440 - self._row8_red_surf.get_width() / 2, 300))
            self.image.blit(self._row8_green_surf,
                            (490 - self._row8_green_surf.get_width() / 2, 300))
            self.image.blit(self._row8_blue_surf,
                            (540 - self._row8_blue_surf.get_width() / 2, 300))
        # 9
        self.image.blit(self._row9_mac_surf,
                        (149 - self._row9_mac_surf.get_width() / 2, 325))
        self.image.blit(self._row9_univ_surf,
                        (249 - self._row9_univ_surf.get_width() / 2, 325))
        self.image.blit(self._row9_dmx_surf,
                        (298 - self._row9_dmx_surf.get_width() / 2, 325))
        self.image.blit(self._row9_col_surf,
                        (364 - self._row9_col_surf.get_width() / 2, 325))
        if self._light_table_macs[8] != "":
            self.image.blit(self._row9_num_surf,
                            (50 - self._row9_num_surf.get_width() / 2, 325))
            self.image.blit(self._row9_red_surf,
                            (440 - self._row9_red_surf.get_width() / 2, 325))
            self.image.blit(self._row9_green_surf,
                            (490 - self._row9_green_surf.get_width() / 2, 325))
            self.image.blit(self._row9_blue_surf,
                            (540 - self._row9_blue_surf.get_width() / 2, 325))
        # 10
        self.image.blit(self._row10_mac_surf,
                        (149 - self._row10_mac_surf.get_width() / 2, 350))
        self.image.blit(self._row10_univ_surf,
                        (249 - self._row10_univ_surf.get_width() / 2, 350))
        self.image.blit(self._row10_dmx_surf,
                        (298 - self._row10_dmx_surf.get_width() / 2, 350))
        self.image.blit(self._row10_col_surf,
                        (364 - self._row10_col_surf.get_width() / 2, 350))
        if self._light_table_macs[9] != "":
            self.image.blit(self._row10_num_surf,
                            (50 - self._row10_num_surf.get_width() / 2, 350))
            self.image.blit(self._row10_red_surf,
                            (440 - self._row10_red_surf.get_width() / 2, 350))
            self.image.blit(self._row10_green_surf,
                            (490 - self._row10_green_surf.get_width() / 2, 350))
            self.image.blit(self._row10_blue_surf,
                            (540 - self._row10_blue_surf.get_width() / 2, 350))
        # 11
        self.image.blit(self._row11_mac_surf,
                        (149 - self._row11_mac_surf.get_width() / 2, 375))
        self.image.blit(self._row11_univ_surf,
                        (249 - self._row11_univ_surf.get_width() / 2, 375))
        self.image.blit(self._row11_dmx_surf,
                        (298 - self._row11_dmx_surf.get_width() / 2, 375))
        self.image.blit(self._row11_col_surf,
                        (364 - self._row11_col_surf.get_width() / 2, 375))
        if self._light_table_macs[10] != "":
            self.image.blit(self._row11_num_surf,
                            (50 - self._row11_num_surf.get_width() / 2, 375))
            self.image.blit(self._row11_red_surf,
                            (440 - self._row11_red_surf.get_width() / 2, 375))
            self.image.blit(self._row11_green_surf,
                            (490 - self._row11_green_surf.get_width() / 2, 375))
            self.image.blit(self._row11_blue_surf,
                            (540 - self._row11_blue_surf.get_width() / 2, 375))
        # 12
        self.image.blit(self._row12_mac_surf,
                        (149 - self._row12_mac_surf.get_width() / 2, 400))
        self.image.blit(self._row12_univ_surf,
                        (249 - self._row12_univ_surf.get_width() / 2, 400))
        self.image.blit(self._row12_dmx_surf,
                        (298 - self._row12_dmx_surf.get_width() / 2, 400))
        self.image.blit(self._row12_col_surf,
                        (364 - self._row12_col_surf.get_width() / 2, 400))
        if self._light_table_macs[11] != "":
            self.image.blit(self._row12_num_surf,
                            (50 - self._row12_num_surf.get_width() / 2, 400))
            self.image.blit(self._row12_red_surf,
                            (440 - self._row12_red_surf.get_width() / 2, 400))
            self.image.blit(self._row12_green_surf,
                            (490 - self._row12_green_surf.get_width() / 2, 400))
            self.image.blit(self._row12_blue_surf,
                            (540 - self._row12_blue_surf.get_width() / 2, 400))
        # 13
        self.image.blit(self._row13_mac_surf,
                        (149 - self._row13_mac_surf.get_width() / 2, 425))
        self.image.blit(self._row13_univ_surf,
                        (249 - self._row13_univ_surf.get_width() / 2, 425))
        self.image.blit(self._row13_dmx_surf,
                        (298 - self._row13_dmx_surf.get_width() / 2, 425))
        self.image.blit(self._row13_col_surf,
                        (364 - self._row13_col_surf.get_width() / 2, 425))
        if self._light_table_macs[12] != "":
            self.image.blit(self._row13_num_surf,
                            (50 - self._row13_num_surf.get_width() / 2, 425))
            self.image.blit(self._row13_red_surf,
                            (440 - self._row13_red_surf.get_width() / 2, 425))
            self.image.blit(self._row13_green_surf,
                            (490 - self._row13_green_surf.get_width() / 2, 425))
            self.image.blit(self._row13_blue_surf,
                            (540 - self._row13_blue_surf.get_width() / 2, 425))
            # 14
        self.image.blit(self._row14_mac_surf,
                        (149 - self._row14_mac_surf.get_width() / 2, 450))
        self.image.blit(self._row14_univ_surf,
                        (249 - self._row14_univ_surf.get_width() / 2, 450))
        self.image.blit(self._row14_dmx_surf,
                        (298 - self._row14_dmx_surf.get_width() / 2, 450))
        self.image.blit(self._row14_col_surf,
                        (364 - self._row14_col_surf.get_width() / 2, 450))
        if self._light_table_macs[13] != "":
            self.image.blit(self._row14_num_surf,
                            (50 - self._row14_num_surf.get_width() / 2, 450))
            self.image.blit(self._row14_red_surf,
                            (440 - self._row14_red_surf.get_width() / 2, 450))
            self.image.blit(self._row14_green_surf,
                            (490 - self._row14_green_surf.get_width() / 2, 450))
            self.image.blit(self._row14_blue_surf,
                            (540 - self._row14_blue_surf.get_width() / 2, 450))
        # 15
        self.image.blit(self._row15_mac_surf,
                        (149 - self._row15_mac_surf.get_width() / 2, 475))
        self.image.blit(self._row15_univ_surf,
                        (249 - self._row15_univ_surf.get_width() / 2, 475))
        self.image.blit(self._row15_dmx_surf,
                        (298 - self._row15_dmx_surf.get_width() / 2, 475))
        self.image.blit(self._row15_col_surf,
                        (364 - self._row15_col_surf.get_width() / 2, 475))
        if self._light_table_macs[14] != "":
            self.image.blit(self._row15_num_surf,
                            (50 - self._row15_num_surf.get_width() / 2, 475))
            self.image.blit(self._row15_red_surf,
                            (440 - self._row15_red_surf.get_width() / 2, 475))
            self.image.blit(self._row15_green_surf,
                            (490 - self._row15_green_surf.get_width() / 2, 475))
            self.image.blit(self._row15_blue_surf,
                            (540 - self._row15_blue_surf.get_width() / 2, 475))
        
        # More on Next Page
        if self._show_more_pages:
            self.image.blit(self._more_pages_footer_surf,
                            ((SCREEN_WIDTH / 2 -
                              self._more_pages_footer_surf.get_width() / 2), 500))

        # Light Count Footer
        self.image.blit(self._light_count_footer_surf,
                        ((SCREEN_WIDTH / 2 -
                          self._light_count_footer_surf.get_width() / 2), 525))

        # Controls
        self.image.blit(self._controls_header_surf,
                        ((SCREEN_WIDTH / 2 -
                          self._controls_header_surf.get_width() / 2), 550))
        self.image.blit(self._control_1_surf, (50,575))
        self.image.blit(self._control_2_surf, (50,600))
        self.image.blit(self._control_3_surf, (50,625))
        self.image.blit(self._control_4_surf, (50,650))
        self.image.blit(self._control_prompt_surf, (50,700))

        # Copyright
        self.image.blit(self._copyright_surf,
                        ((SCREEN_WIDTH / 2 -
                          self._copyright_surf.get_width() / 2), 775))


class LifxLight(Light):
    """Custom subclass of Light(LifxLAN), to include our attributes,
       like DMX Start Address and RGB based values.
       DMX Start Address must be 1-510, assumes 3x addresses per light."""        

    # Annotate object-level variables
    # 8b's are ints 0-255, 16b's are ints 0-65535
    _red_8b: int
    _green_8b: int
    _blue_8b: int
    _hue_16b: int
    _sat_16b: int
    _bri_16b: int
    _cct: int
    _dmx_universe: int
    _dmx_start_address: int
    _frame_counter: list[int]
    _last_update_frame: int
    _is_update_needed: bool

    def __init__(self, mac_address: str, ip_address: str, dmx_universe: int,
                 dmx_start_address: int, frame_counter) -> None:
        super().__init__(mac_address, ip_address)
        self._red_8b = 0
        self._green_8b = 0
        self._blue_8b = 0
        self._hue_16b = 0
        self._sat_16b = 0
        self._bri_16b = 0
        self._cct = 2700 # Kelvin must be provided, but not used in RGB mode.
        self._dmx_universe = dmx_universe
        self._dmx_start_address = dmx_start_address
        self._frame_counter = frame_counter
        self._last_update_frame = 0
        self._is_update_needed = False

    def get_dmx_start(self) -> int:
        """Returns the DMX Start Address."""
        return self._dmx_start_address

    def get_dmx_universe(self) -> int:
        """Returns the DMX Universe."""
        return self._dmx_universe

    def get_rgb_8b(self) -> tuple:
        """Return the tuple for current RGB 8b values."""
        return ((self._red_8b, self._green_8b, self._blue_8b))

    def force_send_color(self) -> None:
        """ Runs the set_color method of super(), sending stored values
            to light."""
        self.set_color((self._hue_16b,
                        self._sat_16b,
                        self._bri_16b,
                        self._cct), 0, 1)
        self._last_update_frame = self._frame_counter[0]
        self._is_update_needed = False

    def send_color_if_needed(self) -> None:
        """ Checks if HSB values have changed, or if it's been 1 second since
             last Lifx send –- if yes, runs the set_color method of super(),
             sending stored values to light. """
        if (self._is_update_needed or
            self._last_update_frame == self._frame_counter[0]):
            self.set_color((self._hue_16b,
                            self._sat_16b,
                            self._bri_16b,
                            self._cct), 0, 1)
        self._last_update_frame = self._frame_counter[0]
        self._is_update_needed = False


    def set_dmx_start(self, new_dmx_start: int) -> None:
        """Sets a new DMX Start Address."""
        self._dmx_start_address = new_dmx_start

    def set_dmx_universe(self, new_dmx_universe: int) -> None:
        """Sets a new DMX Universe."""
        self._dmx_universe = new_dmx_universe
        
    def store_color(self, rgb_tuple: tuple) -> None:
        """Stores the Red, Green, and Blue colors provided.
           Converts the RGB values to HSV, and stores those values also."""
        self._red_8b = rgb_tuple[0]
        self._green_8b = rgb_tuple[1]
        self._blue_8b = rgb_tuple[2]
        # Use built in colorsys method to convert to HSV values
        temp_hsv = colorsys.rgb_to_hsv(self._red_8b / 255,
                                       self._green_8b / 255,
                                       self._blue_8b / 255)
        self._hue_16b = temp_hsv[0] * 65535
        self._sat_16b = temp_hsv[1] * 65535
        self._bri_16b = temp_hsv[2] * 65535
        self._is_update_needed = True


### MAIN ###
def main() -> None:
    """The main program module."""
    # Annotate and initialize variables.
##    screen_width: int = 600
##    screen_height: int = 800
    screen_caption: str = "OSU sACN-to-LifxLAN"
    screen: pygame.Surface = pygame.display.set_mode((SCREEN_WIDTH,
                                                      SCREEN_HEIGHT))
    pygame.display.set_caption(screen_caption)
    clock: pygame.time.Clock = pygame.time.Clock()
    user_quit: list[bool] = [False] # List for mutable w/in classes
    event: pygame.event.Event
    current_display: list[int] = [1] # List for mutable w/in classes
    fps: list[int] = [30] # List for mutable w/in classes
    frame_counter: list[int] = [0] # List for mutable w/in classes
    splash_screen: SplashScreen
    splash_counter: int = 0
    main_screen: MainScreen
    receiver: sacn.sACNreceiver
    valid_keys: list[int] = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4,
                             pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8,
                             pygame.K_9, pygame.K_0, pygame.K_RETURN,
                             pygame.K_BACKSPACE]


    ### SACN SETUP ###
    # Create the sACN receiver
    receiver = sacn.sACNreceiver()
    receiver.start()

    def callback(packet):  # packet type: sacn.DataPacket
##        nonlocal test_value
        if packet.dmxStartCode == 0x00: # ignore non-DMX-data packets
##            this_packet = packet.dmxData
            main_screen.packet_received(packet)

    # Method to process each DMX data packet that's received
##    receiver.register_listener('universe', callback, universe=1) # listens on universe 1
##    receiver.register_listener('universe', callback, universe=2) # also listens on universe 2
##    receiver.register_listener('universe', callback, universe=3)
##    receiver.register_listener('universe', callback, universe=4)
##    @receiver.listen_on('universe', universe=23)

    ### LIFX CONTROLER SETUP ###
    # Set Status Message, may never be seen under Splash Screen
##    main_screen.set_status_message("Discovering lights...", 150)
    
    lifxlan = LifxLAN()
    discovered_lights = lifxlan.get_lights()

    for each_light in discovered_lights:
        print(each_light.get_mac_addr())

    # Send number of discovered lights to Status Message.
##    main_screen.set_status_message(("Discovered " +
##                                    str(len(discovered_lights)) + " lights."),
##                                   150)

##    ### ADD TEST LIGHTS ###
##    discovered_lights.append(Light("d0:73:d5:a0:cd:bf", "10.101.1.101"))
##    discovered_lights.append(Light("d0:73:d5:a0:ca:e2", "10.101.1.102"))
##    discovered_lights.append(Light("d0:73:d5:a1:08:32", "10.101.1.103"))
##    discovered_lights.append(Light("d0:73:d5:a0:fa:19", "10.101.1.104"))
##    discovered_lights.append(Light("d0:73:d5:a0:cb:18", "10.101.1.105"))
##    discovered_lights.append(Light("d0:73:d5:a0:f6:45", "10.101.1.106"))
##    discovered_lights.append(Light("d0:73:d5:a0:f6:d2", "10.101.1.107"))
##    discovered_lights.append(Light("d0:73:d5:a0:f8:11", "10.101.1.108"))
##    discovered_lights.append(Light("d0:73:d5:a0:cd:31", "10.101.1.109"))
##    discovered_lights.append(Light("d0:73:d5:a0:cb:34", "10.101.1.110"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:aa", "10.101.1.111"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:bb", "10.101.1.112"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:cc", "10.101.1.113"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:dd", "10.101.1.113"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:ee", "10.101.1.113"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:ff", "10.101.1.113"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:gg", "10.101.1.113"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:hh", "10.101.1.113"))
##    discovered_lights.append(Light("aa:aa:aa:aa:aa:ii", "10.101.1.113"))


    ### MATCH AND SORT LIGHTS ###
    for each_light in discovered_lights:
        if each_light.get_mac_addr() in expected_lights:
            matched_lights.append(LifxLight(each_light.get_mac_addr(),
                                            each_light.get_ip_addr(),
                                            expected_lights[each_light.get_mac_addr()][0],
                                            expected_lights[each_light.get_mac_addr()][1],
                                            frame_counter))
            missing_macs.remove(each_light.get_mac_addr())
        else:
            unexpected_lights.append(LifxLight(each_light.get_mac_addr(),
                                               each_light.get_ip_addr(),
                                               -1, -1, frame_counter))



    ### SCREEN SETUPS ###
    splash_screen = SplashScreen()
    main_screen = MainScreen(receiver, current_display, matched_lights,
                             expected_lights, unexpected_lights, missing_macs,
                             user_quit, fps)



    ### GUI LOOP ###
    # Process these events until the user chooses to quit.
    while not user_quit[0]:

        # Define FPS for GUI
        clock.tick(fps[0])

        # Increment frame count, if over fps, reset to 0
        frame_counter[0] += 1
        if frame_counter[0] > fps[0]:
            frame_counter[0] = 0

        # Tell all lights to update Lifx data for this frame
        main_screen.update_lights_this_frame()

        # Process user input.
        for event in pygame.event.get():

            #Process a quit choice.
            if event.type == pygame.QUIT:
                user_quit[0] = True

            # Process key presses.
            if event.type == pygame.KEYDOWN:

                if event.key in valid_keys:
                    if current_display[0] is DISPLAY_MAIN_SCREEN:
                        main_screen.valid_key_pressed(event)

        ### UPDATE & DRAW ###
        # Update the Universes in the Receiver
        for each_new_universe in main_screen.get_universes_to_add():
            receiver.register_listener('universe', callback, universe=each_new_universe)
        for each_old_universe in main_screen.get_universes_to_remove():
            receiver.remove_listener_from_universe(each_old_universe)
        
        # Draw the elements on the screen.
        if current_display[0] is DISPLAY_SPLASH_SCREEN:
            screen.blit(splash_screen.image, (0,0))
            splash_counter += 1
            if splash_counter == 60:
                current_display[0] = DISPLAY_MAIN_SCREEN
                splash_counter = 0
        elif current_display[0] is DISPLAY_MAIN_SCREEN:
            main_screen.update()
            screen.blit(main_screen.image, (0,0))

        # Show the display.
        pygame.display.flip()
        
    # Quit and cleanup.
    pygame.quit()
    sys.exit()

main()
    
    
