from lib.helpers import *

vowels = []
textsize = 14
titlesize = 20
textbold = False
textitalic = False
slidecounter = False
outputfilename_override = None
upper = False
lower = False
fontcolor = ''
fontfamily = 'Calibri'
defaultColors = ['#000000', '#00ff00'] # all besides solution , solution color only

class word:
    def __init__(self,_word):
        self.scrambled = ' '.join([self.scramble(ele) for ele in _word.split()])
        self.solution = _word

    def scramble(self,ele):
        for c in ele:
            for v in vowels:
                if(c == v):
                    ele = ele.replace(v,"_")
        new_w = ''.join(ele)
        return new_w

class ppt:
    def __init__(self,title,list_words):
        self.title = title
        self.slide_words = list_words # has a limit, for single its 30 and double it is 60

class generate:
    def __init__(self, file_csv, mode, qty, settings, window:sg.Window, key_log:str):
        self.file = file_csv
        self.mode = mode
        self.max = qty
        self.words = []
        self.titles = []
        self.output_filename = None
        self.finished_slides = []   # all slides have been parsed, e.g. 65 animals will return 3 ppts with 30, 30, 5 words
        self.gui_settings(val=settings)
        self.output = {}

        self.logger = Logger(window,key_log)
        self.logger.clear_text()
        self.output_folder = 'output/missing_vowel/'

        self.parse_file()

    def gui_settings(self, val):
        self.file = val['-file_path_wordlist-']
        self.mode = val['-mode_option-']
        self.max = val['-qty-']

        if val['-add_custom_filename-'] and val['-custom_filename-']:
            self.output_filename = val['-custom_filename-']
        else:
            self.output_filename = None
        global slidecounter, textsize, textbold, textitalic, fontfamily, defaultColors, titlesize, upper, lower
        slidecounter = val['-add_slidecounter-']
        textsize = val['-font_size-']
        titlesize = val['-title_size-']
        textbold = val['-bold-']
        textitalic = val['-italic-']
        fontfamily = val['-font_style-']
        upper = val['-RADIO1_upper-']
        lower = val['-RADIO1_lower-']
        defaultColors = val['-default_colors-']

        vowels.clear()
        for each in val['-vowels_to_exclude-']:
            vowels.append(each.lower())
            vowels.append(each.upper())

    def parse_file(self):
        row_count = 1
        with open(self.file,mode='r',encoding='utf-8-sig') as file_obj:
            reader_obj = csv.reader(file_obj)
            slide = None
            last_title = ""
            for row in reader_obj:
                line = row[0].strip()
                if(line[-1] == '|'):                # if it is NOT a slide
                    self.words.append(word(line[:-1]))
                else:                              # if it is a slide
                    firstword = line.split('|')[0]
                    slide = line.split('|')[1]
                    last_title = slide
                    self.words.append(word(firstword))
                    self.titles.append(slide)
                row_count += 1
            leftover = len(self.words) - (len(self.titles)*self.max)
            slide_c = 2
            while(leftover > 0):
                self.titles.append(last_title + F"-{slide_c}")
                leftover -= self.max
                slide_c += 1

        last_title = ""
        pushingP = []
        for i in range(len(self.titles)):
            prev_title = self.titles[i]
            last_title = prev_title
            for j in range(self.max):
                try:
                    pushingP.append(self.words[j])
                    if(len(pushingP) == self.max):
                        self.logger.log(f"adding new node: {prev_title} ({len(pushingP)})")
                        self.finished_slides.append((prev_title,pushingP))
                        pushingP = []
                        self.words = self.words[self.max:]
                except:
                    if(len(self.words) != 0):
                        self.logger.log(f"adding new node: {prev_title} ({len(pushingP)})")
                        self.finished_slides.append((prev_title,self.words))
                        pushingP = []
                        self.words = self.words[self.max:]


        # clearing old data
        self.titles.clear()

        # Generating ppt now
        count_words = 0
        for each in self.finished_slides:
            count_words += len(each[1])

        self.logger.log(F'Generating PPT consisting of {len(self.finished_slides)} slides ({len(self.finished_slides*2)} with solutions) and contains {count_words} words')

        prs = Presentation()
        slide_counter = 1
        prev_slide = "None"
        for each in self.finished_slides:
            self.logger.log(f"Adding slide: {each[0]} (words: {len(each[1])})")
            list_words = each[1]
            title = prs.slide_layouts[5]
            slide_scrambled = prs.slides.add_slide(title)
            slide1 = slide_scrambled.shapes

            slide1.title.text = each[0]

            if(prev_slide == each[0] and slidecounter):
                slide_counter += 1
                slide1.title.text = each[0] + F'-{slide_counter}'

            elif(slidecounter):
                prev_slide = each[0]
                slide_counter = 1

            slide1.title.text_frame.paragraphs[0].font.size = Pt(titlesize)

            rows = len(list_words)
            cols = 2

            if(self.mode == 'double'):
                rows = math.ceil(len(list_words)/2)
                self.logger.log(f"double mode - col splitted: {rows} instead of {len(list_words)}")
                cols = 4

            left = Inches(3.05)
            top = Inches(1.2)
            if(self.mode == 'double'):
                left = Inches(2.05)
                top = Inches(1.2)

            width = Inches((len(list_words)/self.max)*6.0)
            height = Inches((len(list_words)/self.max)*6.0)

            slide1_table = slide1.add_table(rows, cols, left, top, width, height).table
            dynamic_size = textsize
            if(rows>18):
                dynamic_size = int(11 - ((len(list_words) / self.max) * 5))  # size 5 if full
            for i in range(rows):
                slide1_table.columns[0].width = Inches(1.5)
                slide1_table.columns[1].width = Inches(1.5)

                text_word = str(each[1][i].scrambled)
                if upper:
                    text_word = text_word.upper()
                if lower:
                    text_word = text_word.lower()

                slide1_table.cell(i, 0).text = text_word
                slide1_table.cell(i,1).text = ''

                colrs = hex_to_rgb(defaultColors[0])
                sol_colrs = hex_to_rgb(defaultColors[1])
                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.color.rgb = RGBColor(colrs[0], colrs[1], colrs[2])
                slide1_table.cell(i, 1).text_frame.paragraphs[0].font.color.rgb = RGBColor(sol_colrs[0], sol_colrs[1], sol_colrs[2])

                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.bold = textbold
                slide1_table.cell(i, 1).text_frame.paragraphs[0].font.bold = textbold
                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.italic = textitalic
                slide1_table.cell(i, 1).text_frame.paragraphs[0].font.italic = textitalic
                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                slide1_table.cell(i, 1).text_frame.paragraphs[0].font.size = Pt(dynamic_size)

                slide1_table.cell(i,0).text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
                slide1_table.cell(i,1).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
                slide1_table.first_row = False

                if(self.mode == 'double'):
                    slide1_table.columns[2].width = Inches(1.5)
                    slide1_table.columns[3].width = Inches(1.5)
                    try:
                        text_word2 = str(each[1][i+rows].scrambled)
                        if upper:
                            text_word2 = text_word2.upper()
                        if lower:
                            text_word2 = text_word2.lower()

                        slide1_table.cell(i, 2).text = text_word2
                    except:
                        slide1_table.cell(i, 2).text = ''
                    slide1_table.cell(i, 3).text = ''

                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.color.rgb = RGBColor(colrs[0], colrs[1], colrs[2])
                    slide1_table.cell(i, 3).text_frame.paragraphs[0].font.color.rgb = RGBColor(sol_colrs[0], sol_colrs[1], sol_colrs[2])
                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.bold = textbold
                    slide1_table.cell(i, 3).text_frame.paragraphs[0].font.bold = textbold
                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.italic = textitalic
                    slide1_table.cell(i, 3).text_frame.paragraphs[0].font.italic = textitalic
                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                    slide1_table.cell(i, 3).text_frame.paragraphs[0].font.size = Pt(dynamic_size)

        slide_counter = 1
        prev_slide = "None"
        for each in self.finished_slides:
            list_words = each[1]
            title2 = prs.slide_layouts[5]
            slide_solution = prs.slides.add_slide(title2)
            slide2 = slide_solution.shapes

            slide2.title.text = each[0] + F' (solution)'
            if(prev_slide == each[0]):
                slide_counter += 1
                slide2.title.text = each[0] + F'-{slide_counter} (solution)'
            else:
                prev_slide = each[0]
                slide_counter = 1
            slide2.title.text_frame.paragraphs[0].font.size = Pt(titlesize)

            rows = len(list_words)
            cols = 2

            if (self.mode == 'double'):
                rows = math.ceil(len(list_words) / 2)
                cols = 4

            left = Inches(3.05)
            top = Inches(1.2)
            if (self.mode == 'double'):
                left = Inches(2.05)
                top = Inches(1.2)

            width = Inches((len(list_words) / self.max) * 6.0)
            height = Inches((len(list_words) / self.max) * 6.0)

            slide2_table = slide2.add_table(rows, cols, left, top, width, height).table
            dynamic_size = textsize
            if (rows > 18):
                dynamic_size = int(11 - ((len(list_words) / self.max) * 5))  # size 5 if full

            for i in range(rows):
                slide2_table.columns[0].width = Inches(1.5)
                slide2_table.columns[1].width = Inches(1.5)

                text_word3 = str(each[1][i].scrambled)
                text_word4 = str(each[1][i].solution)
                if upper:
                    text_word3 = text_word3.upper()
                    text_word4 = text_word4.upper()

                if lower:
                    text_word3 = text_word3.lower()
                    text_word4 = text_word4.lower()


                slide2_table.cell(i, 0).text = text_word3
                slide2_table.cell(i, 1).text = text_word4
                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.size = Pt(dynamic_size)

                colrs = hex_to_rgb(defaultColors[0])
                sol_colrs = hex_to_rgb(defaultColors[1])
                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.color.rgb = RGBColor(colrs[0], colrs[1], colrs[2])
                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.color.rgb = RGBColor(sol_colrs[0], sol_colrs[1], sol_colrs[2])
                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.bold = textbold
                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.bold = textbold
                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.italic = textitalic
                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.italic = textitalic
                slide2_table.first_row = False

                if(self.mode == 'double'):
                    slide2_table.columns[2].width = Inches(1.5)
                    slide2_table.columns[3].width = Inches(1.5)
                    try:
                        text_word5 = str(each[1][i+rows].solution)
                        text_word6 = str(each[1][i+rows].scrambled)
                        if upper:
                            text_word5 = text_word5.upper()
                            text_word6 = text_word6.upper()

                        if lower:
                            text_word5 = text_word5.lower()
                            text_word6 = text_word6.lower()
                        slide2_table.cell(i, 3).text = text_word5
                        slide2_table.cell(i, 2).text = text_word6
                    except:
                        slide2_table.cell(i, 2).text = ''
                        slide2_table.cell(i, 3).text = ''

                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.color.rgb = RGBColor(colrs[0], colrs[1], colrs[2])
                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.color.rgb = RGBColor(sol_colrs[0], sol_colrs[1], sol_colrs[2])
                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.bold = textbold
                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.bold = textbold
                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.italic = textitalic
                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.italic = textitalic
            slide_counter+=1

        outputfile = None
        if self.output_filename:
            outputfile = F'{self.output_folder}{self.output_filename}.pptx'
        else:
            outputfile = F'{self.output_folder}/missing_vowels_{self.mode}_{self.max}_slides.pptx'

        self.logger.log(f'Saving file as: {outputfile}')
        check_folder(self.output_folder)
        prs.save(outputfile)
        self.logger.log('Done ✓')

        self.output = {'slides_amount': len(self.finished_slides), 'words_amount':count_words, 'filename':outputfile.split('/')[-1]}