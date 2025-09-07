from lib.helpers import *


class WindowGUI:
    def __init__(self, settings):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])

        self.font = self.settings['font']
        self.font_normal = self.settings['font_normal']

        self.bpicon_base64 = convert_to_bytes(self.settings['images']['icon'])

        self.width = 800
        self.height = 320

    def launch(self):
        layout = [
            [sg.Push(),
             sg.Text("Do you want to add page numbers to a new or existing Presentation?", font=('Arial', 18, 'bold')),
             sg.Push()],
            [sg.Push(), sg.Combo(['New', 'Existing'], default_value='New', readonly=True, key='-newold-'),
             sg.Push()],
            [
                sg.Push(),
                sg.Button('Cancel', key='-close-'),
                sg.Button('Ok', key='-ok-'),
                sg.Push(),
            ],
        ]
        self.window = sg.Window("New or existing Presentation?",
                                layout=layout,
                                resizable=to_bool(self.settings["window_resizable"]),
                                grab_anywhere=to_bool(self.settings["drag_window_anywhere"]),
                                font=self.settings["font_normal"],
                                button_color=self.settings['buttons']['button_color'],
                                auto_size_buttons=True,
                                finalize=True
                                )
        while True:
            event, values = self.window.read()

            if event == "Exit" or event == '-close-' or event == sg.WIN_CLOSED:
                break

            elif event == '-ok-':
                choice = values["-newold-"]

                if choice == 'New':
                    self.newpresentation()
                    break

                elif choice == 'Existing':
                    self.oldpresentation()
                    break


        self.window.close()

    def addpgnonew(self, word):

        txBox2 = self.slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0 + Inches(1), 0 + Inches(0.1),
                                        (self.presentation.slide_width), Inches(0.5))

        if (self.s % 2) != 0:
            txBox2.left = Inches(float((float(self.SW) - float(self.shapeleft)) - float(self.shapewidth)))
        else:
            txBox2.left = Inches(float(self.shapeleft))
        txBox2.width = Inches(float(self.shapewidth))
        txBox2.height = Inches(float(self.shapeheight))
        txBox2.fill.background()
        txBox2.line.fill.background()
        tf2 = txBox2.text_frame
        if self.textvalign == "Top":
            tf2.vertical_anchor = MSO_ANCHOR.TOP
        elif self.textvalign == "Middle":
            tf2.vertical_anchor = MSO_ANCHOR.MIDDLE
        elif self.textvalign == "Bottom":
            tf2.vertical_anchor = MSO_ANCHOR.BOTTOM
        p2 = tf2.paragraphs[0]
        if (self.s % 2) == 0:
            if self.texthalign == "Outside":
                p2.alignment = PP_ALIGN.LEFT
            elif self.texthalign == "Centre":
                p2.alignment = PP_ALIGN.CENTER
            elif self.texthalign == "Inside":
                p2.alignment = PP_ALIGN.RIGHT
        else:
            if self.texthalign == "Outside":
                p2.alignment = PP_ALIGN.RIGHT
            elif self.texthalign == "Centre":
                p2.alignment = PP_ALIGN.CENTER
            elif self.texthalign == "Inside":
                p2.alignment = PP_ALIGN.LEFT
        run2 = p2.add_run()
        if self.pgformat == "1":
            run2.text = str(word)
        elif self.pgformat == "2":
            run2.text = str(word) + " of " + str(self.grandtotal)
        elif self.pgformat == "3":
            run2.text = "Page " + str(word)
        elif self.pgformat == "4":
            run2.text = "Page. " + str(word)
        elif self.pgformat == "5":
            run2.text = "Page, " + str(word)
        elif self.pgformat == "6":
            run2.text = "Page " + str(word) + " of " + str(self.grandtotal)
        elif self.pgformat == "7":
            run2.text = "Pg " + str(word)
        elif self.pgformat == "8":
            run2.text = "Pg. " + str(word)
        elif self.pgformat == "9":
            run2.text = "Pg, " + str(word)
        elif self.pgformat == "10":
            run2.text = "Pg " + str(word) + " of " + str(self.grandtotal)
        # run2.text = str(word)
        effectRef = txBox2._element.xpath('.//p:style/a:effectRef')[0]
        effectRef.set('idx', '0')
        font = run2.font
        font.color.theme_color = MSO_THEME_COLOR.ACCENT_1
        font.color.rgb = RGBColor(0, 0, 0)
        font.name = self.pgfont
        font.size = Pt(int(self.fontsize))
        if self.pgnobold == True:
            font.bold = True
        if self.pgnoitalic == True:
            font.italic = True
        txBox2.top = Inches(float(self.shapetop))

    def newpresentation(self):
        self.fonts = sg.Text.fonts_installed_list()
        self.pgnotextalign = ["Outside", "Centre", "Inside"]
        self.pgnoformatlist = ["1", "1 of 10", "Page 1", "Page. 1", "Page, 1", "Page 1 of 10", "Pg 1",
                               "Pg. 1", "Pg, 1", "Pg 1 of 10"]
        self.pgnotextalign2 = ["Top", "Middle", "Bottom"]
        self.pgnofontsizes = ["10", "12", "14", "16", "18", "20", "22", "24", "26", "28", "30",
                              "32", "34", "36", "38", "40"]
        self.bpicon_base64 = convert_to_bytes(self.settings['images']['icon'])
        sg.theme(self.settings['mainTheme'])
        self.width = 800
        self.height = 670

        layout = [

            [sg.Push(), sg.Text("Page setup", font=('Arial', 18, 'bold')), sg.Push()],

            [sg.Push(), sg.Text("All sizes are in inches", font=('italic', 12)), sg.Push()],

            [sg.Push(), sg.Text("Slide width"), sg.InputText(key='-SW-', default_text="8.25", size=(4, 1)),
             sg.Text("Slide height"),
             sg.InputText(key='-SH-', default_text="8.25", size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("Shape setup", font=('Arial', 18, 'bold')), sg.Push()],

            [sg.Push(), sg.Text("All sizes are in inches", font=('italic', 12)), sg.Push()],

            [sg.Push(), sg.Text("Shape width"), sg.InputText(key='-SSW-', default_text="2", size=(4, 1)),
             sg.Text("Shape height"), sg.InputText(key='-SSH-', default_text="0.5", size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("Distance from outside margin"),
             sg.InputText(key='-SL-', default_text="0", size=(4, 1)),
             sg.Text("Shape top (distance from the top)"), sg.InputText(key='-ST-', default_text="7.75", size=(4, 1)),
             sg.Push()],

            [sg.Push(), sg.Text("Font/Formatting", font=('Arial', 18, 'bold')), sg.Push()],

            [sg.Push(), sg.Text("Page no text"),
             sg.Combo(self.pgnoformatlist, size=(15, 15), default_value=self.pgnoformatlist[1],
                      readonly=True, change_submits=True, key='-PGFORMAT-'), sg.Push()],

            [sg.Push(), sg.Text("Font"),
             sg.Combo(self.fonts, size=(30, 20), default_value=self.fonts[1], readonly=True,
                      change_submits=True, key='-list-'), sg.Text("Page 1", font=('Arial'), key='-preview-'),
             sg.Push()],

            [sg.Push(), sg.Text("Font Size"),
             sg.Combo(self.pgnofontsizes, size=(4, 15), default_value=self.pgnofontsizes[5],
                      readonly=True, change_submits=True, key='-pgnofontsize-'), sg.Text("Text align"),
             sg.Combo(self.pgnotextalign, size=(7, 5), default_value=self.pgnotextalign[1], readonly=True,
                      change_submits=True,
                      key='-pgnoalign-'), sg.Text("Text align"),
             sg.Combo(self.pgnotextalign2, size=(7, 5), default_value=self.pgnotextalign2[1],
                      readonly=True, change_submits=True, key='-pgnoalign2-'),
             sg.Checkbox('Bold', default=False, key='-pgnobold-'),
             sg.Checkbox('Italic', default=False, key='-pgnoitalic-'), sg.Push()],

            [sg.Push(), sg.Text("File/Setup", font=('Arial', 18, 'bold')), sg.Push()],

            [sg.Push(), sg.Text("How many pages do you want to create?"),
             sg.InputText(key='-PGAMOUNT-', default_text="110", size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("What page do you want to start adding page numbers from?"),
             sg.InputText(key='-PGAMOUNTFROM-', default_text="1", size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("What page do you want to add numbers to?"),
             sg.InputText(key='-PGAMOUNTTO-', default_text="110", size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("What number should we start from?"),
             sg.InputText(key='-PGSTART-', default_text="1", size=(4, 1)), sg.Push()],

            [
                sg.Push(),
                sg.In(size=(25, 1), enable_events=True, key="-EXPORTFILE-"),
                sg.FileSaveAs(initial_folder='tools/insert_page_numbers/',file_types=(("PowerPoint files", "*.pptx"),),
                              default_extension="*.pptx", ),
                sg.Push(),
            ],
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

        window = sg.Window("Add page numbers...",
                           layout,
                           resizable=to_bool(self.settings['window_resizable']),
                           grab_anywhere=to_bool(self.settings['drag_window_anywhere']),
                           font=self.settings['font_normal'],
                           size=(self.width, self.height),
                           button_color=self.settings['buttons']['button_color'],
                           auto_size_buttons=True,
                           finalize=True)
        self.logger = Logger(window, '-console_log-')
        while True:
            event, values = window.read()

            if event == "-list-":
                previewfont = values['-list-']
                window['-preview-'].update(font=(previewfont, 12))

            if event == "Exit" or event == 'Cancel' or event == sg.WIN_CLOSED:
                break

            elif event == 'Ok':
                self.logger.clear_text()
                self.SW = values["-SW-"]
                self.SH = values["-SH-"]
                self.exportfile = values["-EXPORTFILE-"]
                self.shapewidth = values["-SSW-"]
                self.shapeheight = values["-SSH-"]
                self.shapeleft = values["-SL-"]
                self.shapetop = values["-ST-"]
                self.pgfont = values["-list-"]
                self.fontsize = values["-pgnofontsize-"]
                self.texthalign = values["-pgnoalign-"]
                self.textvalign = values["-pgnoalign2-"]
                self.pgnobold = values["-pgnobold-"]
                self.pgnoitalic = values["-pgnoitalic-"]
                self.pgno = values["-PGAMOUNT-"]
                self.pgfrom = values["-PGAMOUNTFROM-"]
                self.pgto = values["-PGAMOUNTTO-"]
                self.pgstart = values["-PGSTART-"]
                self.pgformat = values["-PGFORMAT-"]
                self.grandtotal = (int(self.pgto) - int(self.pgfrom)) + int(self.pgstart)

                if self.pgformat == "1":
                    self.pgformat = "1"
                elif self.pgformat == "1 of 10":
                    self.pgformat = "2"
                elif self.pgformat == "Page 1":
                    self.pgformat = "3"
                elif self.pgformat == "Page. 1":
                    self.pgformat = "4"
                elif self.pgformat == "Page, 1":
                    self.pgformat = "5"
                elif self.pgformat == "Page 1 of 10":
                    self.pgformat = "6"
                elif self.pgformat == "Pg 1":
                    self.pgformat = "7"
                elif self.pgformat == "Pg. 1":
                    self.pgformat = "8"
                elif self.pgformat == "Pg, 1":
                    self.pgformat = "9"
                elif self.pgformat == "Pg 1 of 10":
                    self.pgformat = "10"

                if self.exportfile == '':
                    self.logger.log('You need to choose where you want your presentation to be saved to!')
                    continue

                if self.pgno == '':
                    self.logger.log('You need to provide a number for the amount of pages you wish to create!')
                    continue
                else:
                    try:
                        value = int(self.pgno)
                        if value <= 0:
                            self.logger.log('You must create at least one page!')
                            continue
                    except:
                        self.logger.log('You can only use numbers for the amount of pages you want to create!')
                        continue
                if self.pgto == '':
                    self.logger.log('You need to provide a number for what page you want to add page numbers to!')
                    continue
                else:
                    try:
                        value = int(self.pgto)
                        if value <= 0:
                            self.logger.log('The page you are numbering to must be above 0!')
                            continue
                        if self.pgto > self.pgno:
                            self.logger.log('You can''t number past the amount of pages in your presentation!')
                            continue
                    except:
                        self.logger.log('You can only use numbers for the page you are numbering to!')
                        continue

                if self.pgfrom == '':
                    self.logger.log('You need to provide a number for what page you want to add page numbers from!')
                    continue
                else:
                    try:
                        value = int(self.pgfrom)
                        if int(value) > int(self.pgto):
                            self.logger.log('Your page from must be equal to or lower than then page to number')
                            continue
                        if int(self.pgfrom) > int(self.pgno):
                            self.logger.log('You can''t number past the amount of pages in your presentation!')
                            continue
                    except:
                        self.logger.log('You can only use numbers for the page you are numbering from!')
                        continue

                if self.pgstart == '':
                    self.logger.log('You need to provide a starting number for your page numbers!')
                    continue
                else:
                    try:
                        value = int(self.pgstart)
                        if value < 0:
                            self.logger.log('You must start your numbering at 0 or above!')
                            continue
                    except:
                        self.logger.log('You can only use numbers for the starting number for your page numbers!')
                        continue

                if self.SW == '':
                    self.logger.log('You need to provide a value for the slide width')
                    continue
                else:
                    try:
                        value = float(self.SW)
                        if value <= 5:
                            self.logger.log('Your slide must be at least 5 inches wide!')
                            continue
                        elif value >= 20:
                            self.logger.log('Your slide must be no bigger than 20 inches wide!')
                            continue
                    except:
                        self.logger.log('You can only use numbers for slide width')
                        continue
                if self.SH == '':
                    self.logger.log('You need to provide a value for the slide height')
                    continue
                else:
                    try:
                        value2 = float(self.SH)
                        if value2 <= 5:
                            self.logger.log('Your slide must be at least 5 inches high!')
                            continue
                        elif value2 >= 20:
                            self.logger.log('Your slide must be no bigger than 20 inches high!')
                            continue
                    except:
                        self.logger.log('You can only use numbers for slide height')
                        continue

                if self.shapewidth == '':
                    self.logger.log('You need to provide a value for the shape width')
                    continue
                else:
                    try:
                        value3 = float(self.shapewidth)
                        if value3 > value:
                            self.logger.log('Your shape shouldn''t be wider than the slide!')
                            continue

                    except:
                        self.logger.log('You can only use numbers for the shape width')
                        continue

                if self.shapeheight == '':
                    self.logger.log('You need to provide a value for the shape height')
                    continue
                else:
                    try:
                        value4 = float(self.shapeheight)
                        if value4 > value2:
                            self.logger.log('Your shape shouldn''t be taller than the slide!')
                            continue
                    except:
                        self.logger.log('You can only use numbers for the shape height')
                        continue
                self.pgno = int(self.pgno)
                self.pgfrom = int(self.pgfrom)
                self.pgto = int(self.pgto)

                self.logger.log('Please wait while your page numbers are added to your presentation...')
                self.prs = self.insertpgnonew()
                self.logger.log('Your page numbers have been added to your presentation!')
                self.prs.save(self.exportfile)
                self.logger.log(f'Saved to: {self.exportfile}')
                self.logger.log('Done ✓')
                continue

    def insertpgnonew(self):
        self.presentation = Presentation()
        self.presentation.slide_width = Inches(float(self.SW))
        self.presentation.slide_height = Inches(float(self.SH))
        layout = self.presentation.slide_masters[0].slide_layouts[6]
        self.s = 0
        self.totalslides = 0
        value = int(self.pgstart)
        for pg in range(1, self.pgno + 1):
            self.slide = self.presentation.slides.add_slide(layout)
            self.s = self.s + 1
            if pg >= self.pgfrom and pg <= self.pgto:
                self.addpgnonew(value)
                value = value + 1
        return self.presentation


    def oldpresentation(self):
        sg.theme(self.settings['mainTheme'])
        self.fonts = sg.Text.fonts_installed_list()
        self.pgnotextalign = ["Outside", "Centre", "Inside"]
        self.pgnoformatlist2 = ["1", "1 of 10", "Page 1", "Page. 1", "Page, 1", "Page 1 of 10", "Pg 1",
                                "Pg. 1", "Pg, 1", "Pg 1 of 10"]
        self.pgnotextalign2 = ["Top", "Middle", "Bottom"]
        self.pgnofontsizes = ["10", "12", "14", "16", "18", "20", "22", "24", "26", "28", "30",
                              "32", "34", "36", "38", "40"]

        self.bpicon_base64 = convert_to_bytes(self.settings['images']['icon'])

        self.width = 800
        self.height = 700

        layout = [
            [sg.Push(), sg.Text("PowerPoint File", font=('Arial', 18, 'bold')), sg.Push()],
            [
                sg.Push(),
                sg.Text("Choose the PowerPoint file you want to add page numbers to"),
                sg.Push(),
            ],
            [
                sg.Push(),
                sg.In(size=(25, 1), enable_events=True, key="-EXPORTFILE-"),
                sg.FileBrowse(initial_folder='tools/insert_page_numbers/',
                              file_types=(("PowerPoint files", "*.pptx"),)),
                sg.Push(),
            ],
            [sg.Push(), sg.Text("Selected Presentation Details", font=('italic', 12)), sg.Push()],

            [sg.Push(), sg.Text("Slide width"),
             sg.InputText(key='-SW-', readonly=True, text_color='#000000', size=(4, 1)),
             sg.Text("Slide height"), sg.InputText(key='-SH-', readonly=True, text_color='#000000', size=(4, 1)),
             sg.Push()],

            [sg.Push(), sg.Text("Page count"),
             sg.InputText(key='-PC-', readonly=True, text_color='#000000', size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("Shape setup", font=('Arial', 18, 'bold')), sg.Push()],

            [sg.Push(), sg.Text("All sizes are in inches", font=('italic', 12)), sg.Push()],

            [sg.Push(), sg.Text("Shape width"), sg.InputText(key='-SSW-', default_text="2", size=(4, 1)),
             sg.Text("Shape height"), sg.InputText(key='-SSH-', default_text="0.5", size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("Distance from outside margin"),
             sg.InputText(key='-SL-', default_text="0", size=(4, 1)),
             sg.Text("Shape top (distance from the top)"), sg.InputText(key='-ST-', default_text="7.75", size=(4, 1)),
             sg.Push()],

            [sg.Push(), sg.Text("Font/Formatting", font=('Arial', 18, 'bold')), sg.Push()],

            [sg.Push(), sg.Text("Page no text"), sg.Combo(self.pgnoformatlist2, size=(15, 15),
                                                          default_value=self.pgnoformatlist2[1], readonly=True,
                                                          change_submits=True, key='-PGFORMAT-'), sg.Push()],

            [sg.Push(), sg.Text("Font"), sg.Combo(self.fonts, size=(30, 20), default_value=self.fonts[1],
                                                  readonly=True, change_submits=True, key='-list-'),
             sg.Text("Page 1", font=('Arial'), key='-preview-'), sg.Push()],

            [sg.Push(), sg.Text("Font Size"),
             sg.Combo(self.pgnofontsizes, size=(4, 15), default_value=self.pgnofontsizes[5],
                      readonly=True, change_submits=True, key='-pgnofontsize-'), sg.Text("Text align"),
             sg.Combo(self.pgnotextalign, size=(7, 5),
                      default_value=self.pgnotextalign[1], readonly=True, change_submits=True, key='-pgnoalign-'),
             sg.Text("Text align"),
             sg.Combo(self.pgnotextalign2, size=(7, 5), default_value=self.pgnotextalign2[1], readonly=True,
                      change_submits=True, key='-pgnoalign2-'),
             sg.Checkbox('Bold', default=False, key='-pgnobold-'),
             sg.Checkbox('Italic', default=False, key='-pgnoitalic-'), sg.Push()],

            [sg.Push(), sg.Text("File/Setup", font=('Arial', 18, 'bold')), sg.Push()],

            [sg.Push(), sg.Text("What page do you want to start adding page numbers from?"),
             sg.InputText(key='-PGAMOUNTFROM-', default_text="1", size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("What page do you want to add numbers to?"),
             sg.InputText(key='-PGAMOUNTTO-', default_text="1", size=(4, 1)), sg.Push()],

            [sg.Push(), sg.Text("What number should we start from?"),
             sg.InputText(key='-PGSTART-', default_text="1", size=(4, 1)), sg.Push()],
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

        window = sg.Window("Add page numbers...",
                           layout=layout,
                           size=(self.width, self.height),
                           resizable=to_bool(self.settings["window_resizable"]),
                           grab_anywhere=to_bool(self.settings["drag_window_anywhere"]),
                           font=self.settings["font_normal"],
                           button_color=self.settings['buttons']["button_color"],
                           auto_size_buttons=True,
                           finalize=True)
        self.logger = Logger(window, '-console_log-')
        while True:
            event, values = window.read()

            if event == "-list-":
                previewfont = values['-list-']
                window['-preview-'].update(font=(previewfont, 12))

            if event == "-EXPORTFILE-":

                self.ppt = values["-EXPORTFILE-"]
                if self.ppt != '':
                    sheight = values["-SSH-"]
                    self.prs = Presentation(self.ppt)
                    try:
                        ESW = self.prs.slide_width.inches
                        ESH = self.prs.slide_height.inches
                        STP = float(ESH) - float(sheight)
                        pagecount = len(self.prs.slides)
                        window['-SW-'].update(value=ESW)
                        window['-SH-'].update(value=ESH)
                        window['-ST-'].update(value=STP)
                        window['-PC-'].update(value=pagecount)
                        window['-PGAMOUNTTO-'].update(value=pagecount)
                    except:
                        self.logger.log('An unknown error has occured!', False)

            if event == "Exit" or event == 'Cancel' or event == sg.WIN_CLOSED:
                break

            elif event == 'Ok':
                self.logger.log('Starting...', False)
                self.SW = values["-SW-"]
                self.SH = values["-SH-"]
                self.exportfile = values["-EXPORTFILE-"]
                self.shapewidth = values["-SSW-"]
                self.shapeheight = values["-SSH-"]
                self.shapeleft = values["-SL-"]
                self.shapetop = values["-ST-"]
                self.pgfont = values["-list-"]
                self.fontsize = values["-pgnofontsize-"]
                self.texthalign = values["-pgnoalign-"]
                self.textvalign = values["-pgnoalign2-"]
                self.pgnobold = values["-pgnobold-"]
                self.pgnoitalic = values["-pgnoitalic-"]
                self.pgfrom = values["-PGAMOUNTFROM-"]
                self.pgto = values["-PGAMOUNTTO-"]
                self.pgstart = values["-PGSTART-"]
                self.pgformat = values["-PGFORMAT-"]
                self.pgcount = values["-PC-"]
                # self.grandtotal = (int(self.pgcount) - int(self.pgstart)) - int(self.pgfrom)
                self.grandtotal = (int(self.pgto) - int(self.pgfrom)) + int(self.pgstart)

                if self.pgformat == "1":
                    self.pgformat = "1"
                elif self.pgformat == "1 of 10":
                    self.pgformat = "2"
                elif self.pgformat == "Page 1":
                    self.pgformat = "3"
                elif self.pgformat == "Page. 1":
                    self.pgformat = "4"
                elif self.pgformat == "Page, 1":
                    self.pgformat = "5"
                elif self.pgformat == "Page 1 of 10":
                    self.pgformat = "6"
                elif self.pgformat == "Pg 1":
                    self.pgformat = "7"
                elif self.pgformat == "Pg. 1":
                    self.pgformat = "8"
                elif self.pgformat == "Pg, 1":
                    self.pgformat = "9"
                elif self.pgformat == "Pg 1 of 10":
                    self.pgformat = "10"

                if self.exportfile == '':
                    self.logger.log('You need to choose a PowerPoint file to add your page numbers to!', False)
                    continue

                if self.pgto == '':
                    self.logger.log('You need to provide a number for what page you want to add page numbers to!',
                                    False)
                    continue
                else:
                    try:
                        value = int(self.pgto)
                        if value <= 0:
                            self.logger.log('The page you are numbering to must be above 0!', False)
                            continue
                        if int(self.pgto) > int(self.pgcount):
                            self.logger.log('You can''t number past the amount of pages in your presentation!', False)
                            continue
                    except:
                        self.logger.log('You can only use numbers for the page you are numbering to!', False)
                        continue

                if self.pgfrom == '':
                    self.logger.log('You need to provide a number for what page you want to add page numbers from!',
                                    False)
                    continue
                else:
                    try:
                        value = int(self.pgfrom)
                        if int(value) > int(self.pgto):
                            self.logger.log('Your page from must be equal to or lower than then page to number', False)
                            continue
                        if int(self.pgfrom) > int(self.pgcount):
                            self.logger.log('You can''t number past the amount of pages in your presentation!', False)
                            continue
                    except:
                        self.logger.log('You can only use numbers for the page you are numbering from!', False)
                        continue
                if self.pgstart == '':
                    self.logger.log('You need to provide a starting number for your page numbers!', False)
                    continue
                else:
                    try:
                        value = int(self.pgstart)
                        if value < 0:
                            self.logger.log('You must start your numbering at 0 or above!', False)
                            continue
                    except:
                        self.logger.log('You can only use numbers for the starting number for your page numbers!',
                                        False)
                        continue

                if self.SW == '':
                    self.logger.log('You need to provide a value for the slide width', False)
                    continue
                else:
                    try:
                        value = float(self.SW)
                        if value <= 5:
                            self.logger.log('Your slide must be at least 5 inches wide!', False)
                            continue
                        elif value >= 20:
                            self.logger.log('Your slide must be no bigger than 20 inches wide!', False)
                            continue
                    except:
                        self.logger.log('You can only use numbers for slide width', False)
                        continue

                if self.SH == '':
                    self.logger.log('You need to provide a value for the slide height', False)
                    continue
                else:
                    try:
                        value2 = float(self.SH)
                        if value2 <= 5:
                            self.logger.log('Your slide must be at least 5 inches high!', False)
                            continue
                        elif value2 >= 20:
                            self.logger.log('Your slide must be no bigger than 20 inches high!', False)
                            continue
                    except:
                        self.logger.log('You can only use numbers for slide height', False)
                        continue

                if self.shapewidth == '':
                    self.logger.log('You need to provide a value for the shape width', False)
                    continue
                else:
                    try:
                        value3 = float(self.shapewidth)
                        if value3 > value:
                            self.logger.log('Your shape shouldn\'t be wider than the slide!', False)
                            continue
                    except:
                        self.logger.log('You can only use numbers for the shape width', False)
                        continue
                if self.shapeheight == '':
                    self.logger.log('You need to provide a value for the shape height', False)
                    continue
                else:
                    try:
                        value4 = float(self.shapeheight)
                        if value4 > value2:
                            self.logger.log('Your shape shouldn\'t be taller than the slide!', False)
                            continue
                    except:
                        self.logger.log('You can only use numbers for the shape height', False)
                        continue

                self.pgcount = int(self.pgcount)
                self.pgfrom = int(self.pgfrom)
                self.pgto = int(self.pgto)

                self.logger.log(f'Your page numbers will be added to pages {self.pgfrom} to {self.pgto} starting at {self.pgstart}')
                self.logger.log('Please wait while your page numbers are added to your presentation...')
                self.prs = self.insertpgnoold()
                self.logger.log('Your page numbers have been added to your presentation!')
                self.exportfile = str(self.exportfile)
                self.prs.save(self.exportfile)
                self.logger.log(f'Saved to: {self.exportfile}')
                self.logger.log('Done ✓')
                continue

    def insertpgnoold(self):
        self.presentation = Presentation(self.exportfile)
        self.s = 0
        self.totalslides = 0
        value = int(self.pgstart)
        for pg in range(1, self.pgcount + 1):
            self.slide = self.presentation.slides[pg - 1]
            self.s = self.s + 1
            if pg >= self.pgfrom and pg <= self.pgto:
                self.addpgnonew(value)
                value = value + 1
        return self.presentation