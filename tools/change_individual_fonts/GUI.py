from lib.helpers import *


class WindowGUI:
    def __init__(self, settings={}):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])

        self.fonts = sg.Text.fonts_installed_list()
        self.fonts.insert(1, "No Change")
        self.pgnotextalign = ["No Change", "Left", "Centre", "Right"]
        self.pgnotextalign2 = ["No Change", "Top", "Middle", "Bottom"]
        self.pgnofontsizes = ["No Change", "10", "12", "14", "16", "18", "20", "22", "24", "26", "28", "30",
                              "32", "34", "36", "38", "40"]

        self.bpicon_base64 = convert_to_bytes(self.settings['images']['icon'])
        # self.shapes = self.get_shapes_names()
        self.width = 800
        self.height = 500

    def launch(self):
        layout = [
            [sg.Push(), sg.Text("PowerPoint File", font=('Arial', 18, 'bold')), sg.Push()],
            [
                sg.Push(),
                sg.Text("Choose the PowerPoint file you wish to change fonts in"),
                sg.Push(),
            ],
            [
                sg.Push(),
                sg.In(size=(25, 1), enable_events=True, key="-EXPORTFILE-"),
                sg.FileBrowse(initial_folder='tools/change_individual_fonts/',
                              file_types=(("PowerPoint files", "*.pptx"),)),
                sg.Push(),
            ],
            [sg.Push(), sg.Text("What shape do you want to replace font in?", font=('Arial', 18, 'bold')),
             sg.Push()],
            [sg.Push(), sg.Text("Shape name"), sg.InputText(key='-SHN-', size=(15, 1)),sg.Button('Show shape names',enable_events=True, key='-show_shape_names-'), sg.Push()],
            [sg.Push(), sg.Radio('Exact Match', "RADIO1", default=True, key="-SORE-"),
             sg.Radio('Similar', "RADIO1", default=False, key="-SORE2-"), sg.Push()],
            [sg.Push(), sg.Text("Choose what font you wish to change all text to in the selected shape name",
                                font=('italic', 12)), sg.Push()],
            [sg.Push(), sg.Text("Font"),
             sg.Combo(self.fonts, size=(30, 20), default_value=self.fonts[1], readonly=True, change_submits=True,
                      key='-list-'),
             sg.Text("Page 1", font=('Arial'), key='-preview-'), sg.Push()],
            [sg.Push(),
             sg.Checkbox('Change font colour?', default=False, enable_events=True, key='-changefont-'),
             sg.In("", visible=False, enable_events=True, key='set_font_color'),
             sg.ColorChooserButton("Choose font colour", size=(15, 1), target='set_font_color', border_width=1,
                                   key='set_font_color_chooser', disabled=True),
             sg.Button("", size=(6, 2), disabled=True, button_color=('#000000', '#000000'), border_width=4,
                       key='colourbox'), sg.Push()],
            [sg.Push(), sg.Text("Font Size"),
             sg.Combo(self.pgnofontsizes, size=(10, 15), default_value=self.pgnofontsizes[0], readonly=True,
                      change_submits=True,
                      key='-pgnofontsize-'), sg.Text("Text align"),
             sg.Combo(self.pgnotextalign, size=(10, 5), default_value=self.pgnotextalign[0], readonly=True,
                      change_submits=True,
                      key='-pgnoalign-'), sg.Text("Text align"),
             sg.Combo(self.pgnotextalign2, size=(10, 5), default_value=self.pgnotextalign2[0], readonly=True,
                      change_submits=True, key='-pgnoalign2-'), sg.Checkbox('Bold', default=False, key='-pgnobold-'),
             sg.Checkbox('Italic', default=False, key='-pgnoitalic-'), sg.Push()],
            [
                sg.Push(),
                sg.Text('Console Log'),
                sg.Multiline(default_text='',
                             size=(80, 5),
                             key='-console_log-',
                             disabled=True,
                             autoscroll=True,
                             font=self.settings['font_extra_small']),
                sg.Push()
            ],
            [
                sg.Push(),
                sg.Button('Cancel'),
                sg.Button('Ok'),
                sg.Push(),
            ],

        ]

        self.window = sg.Window("Change individual fonts...",
                                layout=layout,
                                size=(self.width, self.height),
                                resizable=to_bool(self.settings['window_resizable']),
                                grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
                                font=self.settings["font_normal"],
                                button_color=self.settings["buttons"]["button_color"],
                                auto_size_buttons=True,
                                
                                finalize=True)
        self.logger = Logger(self.window, '-console_log-')
        while True:
            event, values = self.window.read()
            try:
                self.exportfile = values["-EXPORTFILE-"]
                self.presentation = Presentation(self.exportfile)
            except:
                pass
            if event == '-changefont-':
                self.CF = values['-changefont-']
                if self.CF == True:
                    self.window['set_font_color_chooser'].update(disabled=False)
                else:
                    self.window['set_font_color_chooser'].update(disabled=True)

            if event == 'set_font_color':
                self.SFC = values['set_font_color']
                if self.SFC != "None":
                    self.window['colourbox'].Update(button_color=(values[event], values[event]))

            if event == "-list-":
                previewfont = values['-list-']
                self.window['-preview-'].update(font=(previewfont, 12))

            if event == "Exit" or event == 'Cancel' or event == sg.WIN_CLOSED:
                break

            if event == '-show_shape_names-':
                if self.exportfile:
                    self.get_shapes_names()
                else:
                    self.logger.log("Please select a PowerPoint file first", False)
                    continue

            if event == 'Ok':
                self.logger.clear_text()
                self.allfont = values["-list-"]
                self.allfontsize = values["-pgnofontsize-"]
                self.alltexthalign = values["-pgnoalign-"]
                self.alltextvalign = values["-pgnoalign2-"]
                self.allfontbold = values["-pgnobold-"]
                self.allfontitalic = values["-pgnoitalic-"]
                self.shapename = values["-SHN-"]
                self.exactmatch = values["-SORE-"]
                self.FC = values["set_font_color"]
                self.CF = values['-changefont-']
                self.CHANGECOLOR = False

                if self.CF == True:
                    self.CHANGECOLOR = True
                    if self.FC == '':
                        self.FC = "#000000"
                    self.FC = self.FC.lstrip('#')
                    self.FC = tuple(int(self.FC[i:i + 2], 16) for i in (0, 2, 4))
                    self.R, self.G, self.B = int(self.FC[0]), int(self.FC[1]), int(self.FC[2])

                if self.exportfile:
                    self.prs = self.changeoneofthefonts()
                    self.prs.save(self.exportfile)
                    self.logger.log('Saving to ' + self.exportfile)
                    self.logger.log('Done ✓')
                    continue
                else:
                    self.logger.log('You need to choose a PowerPoint file to change your fonts in!')
                    continue

        self.window.close()

    def changeoneofthefonts(self):
        self.s = 0
        self.totalslides = len(self.presentation.slides)

        slides = [slide for slide in self.presentation.slides]
        shapes = []
        for slide in slides:
            self.logger.log('Processing slide ' + str(self.s + 1) + ' of ' + str(self.totalslides))
            group_shapes = [
                shp for shp in slide.shapes
                if shp.shape_type == MSO_SHAPE_TYPE.GROUP
            ]
            for group_shape in group_shapes:
                for shape in group_shape.shapes:
                    if self.exactmatch == False:
                        if shapename in shape.name:
                            if shape.has_text_frame:
                                self.logger.log('Changing font of shape ' + shape.name)
                                text_frame = shape.text_frame
                                if self.alltextvalign == "Top":
                                    text_frame.vertical_anchor = MSO_ANCHOR.TOP
                                elif self.alltextvalign == "Middle":
                                    text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                                elif self.alltextvalign == "Bottom":
                                    text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
                                for paragraph in text_frame.paragraphs:
                                    if self.alltexthalign == "Left":
                                        paragraph.alignment = PP_ALIGN.LEFT
                                    elif self.alltexthalign == "Centre":
                                        paragraph.alignment = PP_ALIGN.CENTER
                                    elif self.alltexthalign == "Right":
                                        paragraph.alignment = PP_ALIGN.RIGHT
                                    for run in paragraph.runs:
                                        font = run.font
                                        if self.allfont != "No Change":
                                            font.name = self.allfont
                                        if self.allfontsize != "No Change":
                                            font.size = Pt(int(self.allfontsize))
                                        if self.allfontbold == True:
                                            font.bold = True
                                        if self.allfontitalic == True:
                                            font.italic = True
                                        if self.CHANGECOLOR == True:
                                            font.color.rgb = RGBColor(self.R, self.G, self.B)
                            if shape.has_table:
                                self.logger.log('Changing font of table ' + shape.name)
                                for row in shape.table.rows:
                                    for cell in row.cells:
                                        text_frame = cell.text_frame
                                        if self.alltextvalign == "Top":
                                            cell.vertical_anchor = MSO_ANCHOR.TOP
                                        elif self.alltextvalign == "Middle":
                                            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                                        elif self.alltextvalign == "Bottom":
                                            cell.vertical_anchor = MSO_ANCHOR.BOTTOM
                                        for paragraph in text_frame.paragraphs:
                                            if self.alltexthalign == "Left":
                                                paragraph.alignment = PP_ALIGN.LEFT
                                            elif self.alltexthalign == "Centre":
                                                paragraph.alignment = PP_ALIGN.CENTER
                                            elif self.alltexthalign == "Right":
                                                paragraph.alignment = PP_ALIGN.RIGHT
                                            for run in paragraph.runs:
                                                font = run.font
                                                if self.allfont != "No Change":
                                                    font.name = self.allfont
                                                if self.allfontsize != "No Change":
                                                    font.size = Pt(int(self.allfontsize))
                                                if self.allfontbold == True:
                                                    font.bold = True
                                                if self.allfontitalic == True:
                                                    font.italic = True
                                                if self.CHANGECOLOR == True:
                                                    font.color.rgb = RGBColor(self.R, self.G, self.B)
                        else:
                            if shapename == shape.name:
                                if shape.has_text_frame:
                                    self.logger.log('Changing font of shape ' + shape.name)
                                    text_frame = shape.text_frame
                                    if self.alltextvalign == "Top":
                                        text_frame.vertical_anchor = MSO_ANCHOR.TOP
                                    elif self.alltextvalign == "Middle":
                                        text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                                    elif self.alltextvalign == "Bottom":
                                        text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
                                    for paragraph in text_frame.paragraphs:
                                        if self.alltexthalign == "Left":
                                            paragraph.alignment = PP_ALIGN.LEFT
                                        elif self.alltexthalign == "Centre":
                                            paragraph.alignment = PP_ALIGN.CENTER
                                        elif self.alltexthalign == "Right":
                                            paragraph.alignment = PP_ALIGN.RIGHT
                                        for run in paragraph.runs:
                                            font = run.font
                                            if self.allfont != "No Change":
                                                font.name = self.allfont
                                            if self.allfontsize != "No Change":
                                                font.size = Pt(int(self.allfontsize))
                                            if self.allfontbold == True:
                                                font.bold = True
                                            if self.allfontitalic == True:
                                                font.italic = True
                                            if self.CHANGECOLOR == True:
                                                font.color.rgb = RGBColor(self.R, self.G, self.B)
                                if shape.has_table:
                                    self.logger.log('Changing font of table ' + shape.name)
                                    for row in shape.table.rows:
                                        for cell in row.cells:
                                            text_frame = cell.text_frame
                                            if self.alltextvalign == "Top":
                                                cell.vertical_anchor = MSO_ANCHOR.TOP
                                            elif self.alltextvalign == "Middle":
                                                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                                            elif self.alltextvalign == "Bottom":
                                                cell.vertical_anchor = MSO_ANCHOR.BOTTOM
                                            for paragraph in text_frame.paragraphs:
                                                if self.alltexthalign == "Left":
                                                    paragraph.alignment = PP_ALIGN.LEFT
                                                elif self.alltexthalign == "Centre":
                                                    paragraph.alignment = PP_ALIGN.CENTER
                                                elif self.alltexthalign == "Right":
                                                    paragraph.alignment = PP_ALIGN.RIGHT
                                                for run in paragraph.runs:
                                                    font = run.font
                                                    if self.allfont != "No Change":
                                                        font.name = self.allfont
                                                    if self.allfontsize != "No Change":
                                                        font.size = Pt(int(self.allfontsize))
                                                    if self.allfontbold == True:
                                                        font.bold = True
                                                    if self.allfontitalic == True:
                                                        font.italic = True
                                                    if self.CHANGECOLOR == True:
                                                        font.color.rgb = RGBColor(self.R, self.G, self.B)

            for shape in slide.shapes:
                if self.exactmatch == False:
                    if self.shapename in shape.name:
                        if shape.has_text_frame:
                            self.logger.log('Changing font of shape ' + shape.name)
                            text_frame = shape.text_frame
                            if self.alltextvalign == "Top":
                                text_frame.vertical_anchor = MSO_ANCHOR.TOP
                            elif self.alltextvalign == "Middle":
                                text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                            elif self.alltextvalign == "Bottom":
                                text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
                            for paragraph in text_frame.paragraphs:
                                if self.alltexthalign == "Left":
                                    paragraph.alignment = PP_ALIGN.LEFT
                                elif self.alltexthalign == "Centre":
                                    paragraph.alignment = PP_ALIGN.CENTER
                                elif self.alltexthalign == "Right":
                                    paragraph.alignment = PP_ALIGN.RIGHT
                                for run in paragraph.runs:
                                    font = run.font
                                    if self.allfont != "No Change":
                                        font.name = self.allfont
                                    if self.allfontsize != "No Change":
                                        font.size = Pt(int(self.allfontsize))
                                    if self.allfontbold == True:
                                        font.bold = True
                                    if self.allfontitalic == True:
                                        font.italic = True
                                    if self.CHANGECOLOR == True:
                                        font.color.rgb = RGBColor(self.R, self.G, self.B)
                        if shape.has_table:
                            self.logger.log('Changing font of table ' + shape.name)
                            for row in shape.table.rows:
                                for cell in row.cells:
                                    text_frame = cell.text_frame
                                    if self.alltextvalign == "Top":
                                        cell.vertical_anchor = MSO_ANCHOR.TOP
                                    elif self.alltextvalign == "Middle":
                                        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                                    elif self.alltextvalign == "Bottom":
                                        cell.vertical_anchor = MSO_ANCHOR.BOTTOM
                                    for paragraph in text_frame.paragraphs:
                                        if self.alltexthalign == "Left":
                                            paragraph.alignment = PP_ALIGN.LEFT
                                        elif self.alltexthalign == "Centre":
                                            paragraph.alignment = PP_ALIGN.CENTER
                                        elif self.alltexthalign == "Right":
                                            paragraph.alignment = PP_ALIGN.RIGHT
                                        for run in paragraph.runs:
                                            font = run.font
                                            if self.allfont != "No Change":
                                                font.name = self.allfont
                                            if self.allfontsize != "No Change":
                                                font.size = Pt(int(self.allfontsize))
                                            if self.allfontbold == True:
                                                font.bold = True
                                            if self.allfontitalic == True:
                                                font.italic = True
                                            if self.CHANGECOLOR == True:
                                                font.color.rgb = RGBColor(self.R, self.G, self.B)
                    else:
                        if self.shapename == shape.name:
                            if shape.has_text_frame:
                                self.logger.log('Changing font of shape ' + shape.name)
                                text_frame = shape.text_frame
                                if self.alltextvalign == "Top":
                                    text_frame.vertical_anchor = MSO_ANCHOR.TOP
                                elif self.alltextvalign == "Middle":
                                    text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                                elif self.alltextvalign == "Bottom":
                                    text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
                                for paragraph in text_frame.paragraphs:
                                    if self.alltexthalign == "Left":
                                        paragraph.alignment = PP_ALIGN.LEFT
                                    elif self.alltexthalign == "Centre":
                                        paragraph.alignment = PP_ALIGN.CENTER
                                    elif self.alltexthalign == "Right":
                                        paragraph.alignment = PP_ALIGN.RIGHT
                                    for run in paragraph.runs:
                                        font = run.font
                                        if self.allfont != "No Change":
                                            font.name = self.allfont
                                        if self.allfontsize != "No Change":
                                            font.size = Pt(int(self.allfontsize))
                                        if self.allfontbold == True:
                                            font.bold = True
                                        if self.allfontitalic == True:
                                            font.italic = True
                                        if self.CHANGECOLOR == True:
                                            font.color.rgb = RGBColor(self.R, self.G, self.B)
                            if shape.has_table:
                                self.logger.log('Changing font of table ' + shape.name)
                                for row in shape.table.rows:
                                    for cell in row.cells:
                                        text_frame = cell.text_frame
                                        if self.alltextvalign == "Top":
                                            cell.vertical_anchor = MSO_ANCHOR.TOP
                                        elif self.alltextvalign == "Middle":
                                            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                                        elif self.alltextvalign == "Bottom":
                                            cell.vertical_anchor = MSO_ANCHOR.BOTTOM
                                        for paragraph in text_frame.paragraphs:
                                            if self.alltexthalign == "Left":
                                                paragraph.alignment = PP_ALIGN.LEFT
                                            elif self.alltexthalign == "Centre":
                                                paragraph.alignment = PP_ALIGN.CENTER
                                            elif self.alltexthalign == "Right":
                                                paragraph.alignment = PP_ALIGN.RIGHT
                                            for run in paragraph.runs:
                                                font = run.font
                                                if self.allfont != "No Change":
                                                    font.name = self.allfont
                                                if self.allfontsize != "No Change":
                                                    font.size = Pt(int(self.allfontsize))
                                                if self.allfontbold == True:
                                                    font.bold = True
                                                if self.allfontitalic == True:
                                                    font.italic = True
                                                if self.CHANGECOLOR == True:
                                                    font.color.rgb = RGBColor(self.R, self.G, self.B)

            self.s = self.s + 1
        return self.presentation

    def get_shapes_names(self):
        self.shapes_names = []
        for slide in self.presentation.slides:
            for shape in slide.shapes:
                self.shapes_names.append(shape.name)
        self.shapes_names = list(set(self.shapes_names))
        self.logger.log(str(self.shapes_names), False)