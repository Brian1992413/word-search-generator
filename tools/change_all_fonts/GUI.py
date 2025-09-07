from lib.helpers import *


class WindowGUI:
    def __init__(self, settings={}):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])

        self.fonts = sg.Text.fonts_installed_list()
        self.fonts.insert(1, "Ignore")

        self.font = self.settings['font']
        self.font_normal = self.settings['font_normal']
        self.default_color = self.settings['colors']['all']

        self.pgnotextalign = ["Ignore", "Left", "Centre", "Right"]
        self.pgnotextalign2 = ["Ignore", "Top", "Middle", "Bottom"]
        self.pgnofontsizes = ["Ignore", "10", "12", "14", "16", "18", "20", "22", "24", "26", "28", "30", "32", "34",
                              "36", "38", "40"]

        self.output_folder = 'output/change_all_fonts/'
        self.bpicon_base64 = convert_to_bytes(self.settings['images']['colorpicker'])
        self.width = 800
        self.height = 400

    def launch(self):
        layout = [
            [sg.Push(), sg.Text("PowerPoint File", font=('Arial', 18, 'bold')), sg.Push()],
            [
                sg.Push(),
                sg.Text("Choose the PowerPoint file you wish to change all fonts in"),
                sg.Push(),
            ],
            [
                sg.Push(),
                sg.In(size=(25, 1), enable_events=True, key="-EXPORTFILE-"),
                sg.FileBrowse(initial_folder='tools/change_all_fonts/', file_types=(("PowerPoint files", "*.pptx"),)),
                sg.Push(),
            ],
            [sg.Push(), sg.Text("Choose what font you wish to change all text to", font=('italic', 12)), sg.Push()],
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
            [
                sg.Push(),
                sg.Text("Font Size"),
                sg.Combo(self.pgnofontsizes, size=(10, 15), default_value=self.pgnofontsizes[0], readonly=True,
                         change_submits=True,
                         key='-pgnofontsize-'),

                sg.Text("Text align (H ?)", tooltip="Horizontal text alignment"),
                sg.Combo(self.pgnotextalign, size=(10, 5), default_value=self.pgnotextalign[0], readonly=True,
                         change_submits=True,
                         key='-pgnoalign-'),

                sg.Text("Text align (V ?)", tooltip="Vertical text alignment"),
                sg.Combo(self.pgnotextalign2, size=(10, 5), default_value=self.pgnotextalign2[0], readonly=True,
                         change_submits=True, key='-pgnoalign2-'),

                [
                    sg.Push(),
                    sg.Checkbox('Bold', default=False, key='-pgnobold-'),
                    sg.Checkbox('Italic', default=False, key='-pgnoitalic-'),
                    sg.Push()
                ],

                sg.Push()
            ],
            [
                sg.Push(),
                sg.Text('Console Log'),
                sg.Multiline(default_text='',
                             size=(80, 3),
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
        self.window = sg.Window(
            "Change All Fonts",
            layout=layout,
            size=(self.width, self.height),
            resizable=to_bool(self.settings['window_resizable']),
            grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
            font=self.settings['font_normal'],
            button_color=self.settings['buttons']['button_color'],
            auto_size_buttons=True,
            finalize=True
        )
        self.logger = Logger(self.window, '-console_log-')
        self.logger.clear_text()

        while True:
            event, values = self.window.read()

            if event == '-changefont-':
                if values['-changefont-']:
                    self.window['set_font_color_chooser'].update(disabled=False)
                else:
                    self.window['set_font_color_chooser'].update(disabled=True)

            elif event == 'set_font_color':
                if values['set_font_color']:
                    self.window['colourbox'].update(button_color=(values[event], values[event]))

            elif event == "-list-":
                self.window['-preview-'].update(font=(values['-list-'], 12))

            elif event == "Exit" or event == 'Cancel' or event == sg.WIN_CLOSED:
                break

            elif event == 'Ok':
                self.exportfile = values["-EXPORTFILE-"]
                self.allfont = values["-list-"]
                self.allfontsize = values["-pgnofontsize-"]
                self.alltexthalign = values["-pgnoalign-"]
                self.alltextvalign = values["-pgnoalign2-"]
                self.allfontbold = values["-pgnobold-"]
                self.allfontitalic = values["-pgnoitalic-"]
                self.FC = values["set_font_color"]
                self.CF = values['-changefont-']
                self.CHANGECOLOR = False

                if self.CF:
                    self.CHANGECOLOR = True
                    if self.FC == '':
                        self.FC = "#000000"
                    self.FC = self.FC.lstrip('#')
                    self.FC = tuple(int(self.FC[i:i + 2], 16) for i in (0, 2, 4))
                    self.R, self.G, self.B = int(self.FC[0]), int(self.FC[1]), int(self.FC[2])

                if self.exportfile:
                    self.logger.clear_text()
                    self.changeallthefonts()
                    self.logger.log('Done ✓')
                else:
                    self.logger.log("You need to choose a the PowerPoint file you wish to change all fonts in!", False)

        self.window.close()

    def addpgnonew(self, word):
        txBox2 = slide.shapes.add_textbox((0 + Inches(2)), (0 + Inches(2)), (presentation.slide_width), Inches(1))
        if (s % 2) != 0:
            txBox2.left = Inches(float((float(SW) - float(shapeleft)) - float(shapewidth)))
        else:
            txBox2.left = Inches(float(shapeleft))
        txBox2.width = Inches(float(shapewidth))
        txBox2.height = Inches(float(shapeheight))
        tf2 = txBox2.text_frame
        if textvalign == "Top":
            tf2.vertical_anchor = MSO_ANCHOR.TOP
        elif textvalign == "Middle":
            tf2.vertical_anchor = MSO_ANCHOR.MIDDLE
        elif textvalign == "Bottom":
            tf2.vertical_anchor = MSO_ANCHOR.BOTTOM
        p2 = tf2.paragraphs[0]
        if (s % 2) == 0:
            if texthalign == "Outside":
                p2.alignment = PP_ALIGN.LEFT
            elif texthalign == "Centre":
                p2.alignment = PP_ALIGN.CENTER
            elif texthalign == "Inside":
                p2.alignment = PP_ALIGN.RIGHT
        else:
            if texthalign == "Outside":
                p2.alignment = PP_ALIGN.RIGHT
            elif texthalign == "Centre":
                p2.alignment = PP_ALIGN.CENTER
            elif texthalign == "Inside":
                p2.alignment = PP_ALIGN.LEFT
        run2 = p2.add_run()
        if pgformat == "1":
            run2.text = str(word)
        elif pgformat == "2":
            run2.text = str(word) + " of " + str(grandtotal)
        elif pgformat == "3":
            run2.text = "Page " + str(word)
        elif pgformat == "4":
            run2.text = "Page. " + str(word)
        elif pgformat == "5":
            run2.text = "Page, " + str(word)
        elif pgformat == "6":
            run2.text = "Page " + str(word) + " of " + str(grandtotal)
        elif pgformat == "7":
            run2.text = "Pg " + str(word)
        elif pgformat == "8":
            run2.text = "Pg. " + str(word)
        elif pgformat == "9":
            run2.text = "Pg, " + str(word)
        elif pgformat == "10":
            run2.text = "Pg " + str(word) + " of " + str(grandtotal)
        # run2.text = str(word)
        font = run2.font
        font.name = pgfont
        font.size = Pt(int(fontsize))
        if pgnobold == True:
            font.bold = True
        if pgnoitalic == True:
            font.italic = True
        txBox2.top = Inches(float(shapetop))

    def changeallthefonts(self):
        self.logger.log(f"Reading file: ...{self.exportfile[-30:]}")
        self.presentation = Presentation(self.exportfile)

        slides = [slide for slide in self.presentation.slides]

        self.logger.log(f"Changing all fonts in {len(slides)} slides")

        shapes = []
        for i, slide in enumerate(slides):
            # TODO: this never seems to be not empty
            self.logger.log(f"Slide {i + 1} of {len(slides)}")
            group_shapes = [
                shp for shp in slide.shapes
                if shp.shape_type == MSO_SHAPE_TYPE.GROUP
            ]
            for group_shape in group_shapes:
                for shape in group_shape.shapes:
                    if shape.has_text_frame:
                        self.logger.log(f"Changing font in shape {shape.name} ({shape.shape_type})")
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
                                if self.allfont != "Ignore":
                                    font.name = self.allfont
                                if self.allfontsize != "Ignore":
                                    font.size = Pt(int(self.allfontsize))
                                if self.allfontbold == True:
                                    font.bold = True
                                if self.allfontitalic == True:
                                    font.italic = True
                                if self.CHANGECOLOR == True:
                                    font.color.rgb = RGBColor(self.R, self.G, self.B)

            for j, shape in enumerate(slide.shapes):
                self.logger.log(f"Shape {j + 1} of {len(slide.shapes)} in [slide {i + 1}]")
                if shape.has_text_frame:
                    self.logger.log(f"Changing font in shape {shape.name} ({shape.shape_type}) in [slide {i + 1}]")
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
                            if self.allfont != "Ignore":
                                font.name = self.allfont
                            if self.allfontsize != "Ignore":
                                font.size = Pt(int(self.allfontsize))
                            if self.allfontbold == True:
                                font.bold = True
                            if self.allfontitalic == True:
                                font.italic = True
                            if self.CHANGECOLOR == True:
                                font.color.rgb = RGBColor(self.R, self.G, self.B)
                if shape.has_table:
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
                                    if self.allfont != "Ignore":
                                        font.name = self.allfont
                                    if self.allfontsize != "Ignore":
                                        font.size = Pt(int(self.allfontsize))
                                    if self.allfontbold == True:
                                        font.bold = True
                                    if self.allfontitalic == True:
                                        font.italic = True
                                    if self.CHANGECOLOR == True:
                                        font.color.rgb = RGBColor(self.R, self.G, self.B)

        self.presentation.save(self.exportfile)
        self.logger.log(f"Saving file: ...{self.exportfile[-30:]} (overwrite)")
