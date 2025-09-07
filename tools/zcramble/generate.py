from lib.helpers import *


class word:
    def __init__(self, _word):
        self.scrambled = ' '.join([self.scramble(ele) for ele in _word.split()])
        self.solution = _word

    def scramble(self, ele):
        original = ele
        ele = list(ele)
        shuffle(ele)
        first_try = ''.join(ele)
        retries = 0
        while (
                first_try == original and retries <= 5):  ## to avoid having words like 'bat', stay 'bat' after shuffle and has limit of retries for words like world war 'ii', they will always be the same
            first_try = list(first_try)
            shuffle(first_try)
            first_try = ''.join(first_try)
            retries += 1

        return first_try


class ppt:
    def __init__(self, title, list_words):
        self.title = title
        self.slide_words = list_words  # has a limit, for single its 30 and double it is 60


class generate:
    def __init__(self, settings, window: sg.Window, key_log: str):
        self.settings = settings
        self.file = self.settings['-file_path_wordlist-']
        self.mode = self.settings['-mode_option-']
        self.slides = []  # list with objects of ppt's, where each ppt has a list of words and a title
        self.max = self.set_max()
        self.finished_slides = []  # all slides have been parsed, e.g. 65 animals will return 3 ppts with 30, 30, 5 words

        self.font_family = self.settings['-font_style-']
        self.font_size = self.settings['-font_size-']
        self.bold = self.settings['-bold-']
        self.italic = self.settings['-italic-']
        self.title_size = self.settings['-title_size-']
        self.add_custom_filename = self.settings['-add_custom_filename-']
        self.custom_filename = self.settings['-custom_filename-']
        self.default_colors = self.settings['-default_colors-']
        self.upper = self.settings['-RADIO1_upper-']
        self.lower = self.settings['-RADIO1_lower-']

        self.output_folder = 'output/zcramble/'

        self.logger = Logger(window, key_log)
        self.logger.clear_text()

        self.parse_file()

    def set_max(self):
        if self.mode == 'single':
            return 30
        elif self.mode == 'double':
            return 60
        else:
            return -1

    def parse_file(self):
        ContentTable = []

        row_count = 1
        with open(self.file, mode='r', encoding='utf-8-sig') as file_obj:
            reader_obj = csv.reader(file_obj)

            slide = None
            for row in reader_obj:
                line = row[0].strip()
                if (line[-1] == '|'):  # if it is NOT a slide
                    if (len(ContentTable[len(ContentTable) - 1][1]) > self.max):
                        sys.exit(
                            F"Error -> max words ({self.max}) per slide is not respected at title: '{ContentTable[len(ContentTable) - 1][0]}' -> word: '{ContentTable[len(ContentTable) - 1][1][-1].solution}' on row {row_count} of the slide.")
                    ContentTable[len(ContentTable) - 1][1].append(word(line[:-1].upper()))
                else:  # if it is a slide
                    firstword = line.split('|')[0]
                    slide = line.split('|')[1]
                    ContentTable.append((slide, [word(firstword.upper())]))
                row_count += 1

        for each in ContentTable:
            self.slides.append(ppt(each[0], each[1]))

        for i in range(len(self.slides)):
            data = self.slides[i]
            firstslide = "None"
            while (len(firstslide) != 0):
                title = data.title
                firstslide = data.slide_words[:self.max]
                if (len(firstslide) != 0):
                    self.finished_slides.append((title, firstslide))
                    data.slide_words = data.slide_words[self.max:]

        # clearing old data
        self.slides.clear()
        ContentTable.clear()

        # Generating ppt now
        count_words = 0
        for each in self.finished_slides:
            count_words += len(each[1])

        self.logger.log(
            f'Generating PPT consisting of {len(self.finished_slides)} slides ({len(self.finished_slides * 2)} with solutions) and contains {count_words} words')

        prs = Presentation()
        slide_counter = 1
        prev_slide = "None"

        # TODO: delete this
        # self.finished_slides = self.finished_slides[:5]

        for each in self.finished_slides:
            self.logger.log(f"Adding slide: {each[0]}")
            list_words = each[1]
            title = prs.slide_layouts[5]
            slide_scrambled = prs.slides.add_slide(title)
            slide1 = slide_scrambled.shapes
            if (prev_slide == each[0]):
                slide_counter += 1
            else:
                prev_slide = each[0]
                slide_counter = 1

            slide1.title.text = each[0] + F'-{slide_counter}'
            slide1.title.text_frame.paragraphs[0].font.size = Pt(self.title_size)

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

            slide1_table = slide1.add_table(rows, cols, left, top, width, height).table
            dynamic_size = int(11 - ((len(list_words) / self.max) * 5))  # size 5 if full
            for i in range(rows):
                colrs = hex_to_rgb(self.default_colors[0])
                slide1_table.columns[0].width = Inches(1.5)
                slide1_table.columns[1].width = Inches(1.5)

                text_word = str(each[1][i].scrambled)
                if self.upper:
                    text_word = text_word.upper()
                if self.lower:
                    text_word = text_word.lower()

                slide1_table.cell(i, 0).text = text_word
                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.color.rgb = RGBColor(colrs[0], colrs[1], colrs[2])
                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.bold = self.bold
                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.italic = self.italic
                slide1_table.cell(i, 0).text_frame.paragraphs[0].font.name = self.font_family
                slide1_table.first_row = False

                if (self.mode == 'double'):
                    slide1_table.columns[2].width = Inches(1.5)
                    slide1_table.columns[3].width = Inches(1.5)
                    try:
                        text_word2 = str(each[1][i + rows].scrambled)
                        if self.upper:
                            text_word2 = text_word2.upper()
                        if self.lower:
                            text_word2 = text_word2.lower()
                        slide1_table.cell(i, 2).text = text_word2

                    except:
                        slide1_table.cell(i, 2).text = ''
                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.color.rgb = RGBColor(colrs[0], colrs[1],
                                                                                               colrs[2])
                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.bold = self.bold
                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.name = self.font_family
                    slide1_table.cell(i, 2).text_frame.paragraphs[0].font.italic = self.italic

        slide_counter = 1
        prev_slide = "None"

        for each in self.finished_slides:
            list_words = each[1]
            title2 = prs.slide_layouts[5]
            slide_solution = prs.slides.add_slide(title2)
            slide2 = slide_solution.shapes

            if (prev_slide == each[0]):
                slide_counter += 1
            else:
                prev_slide = each[0]
                slide_counter = 1
            slide2.title.text = each[0] + F'-{slide_counter} (solution)'
            slide2.title.text_frame.paragraphs[0].font.size = Pt(self.title_size)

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
            dynamic_size = int(11 - ((len(list_words) / self.max) * 5))  # size 5 if full

            for i in range(rows):
                colrs = hex_to_rgb(self.default_colors[0])
                sol_colrs = hex_to_rgb(self.default_colors[1])
                slide2_table.columns[0].width = Inches(1.5)
                slide2_table.columns[1].width = Inches(1.5)

                text_word3 = str(each[1][i].scrambled)
                text_word4 = str(each[1][i].solution)
                if self.upper:
                    text_word3 = text_word3.upper()
                    text_word4 = text_word4.upper()
                if self.lower:
                    text_word3 = text_word3.lower()
                    text_word4 = text_word4.lower()

                slide2_table.cell(i, 0).text = text_word3
                slide2_table.cell(i, 1).text = text_word4

                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.color.rgb = RGBColor(colrs[0], colrs[1], colrs[2])
                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.name = self.font_family
                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.bold = self.bold
                slide2_table.cell(i, 0).text_frame.paragraphs[0].font.italic = self.italic

                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.color.rgb = RGBColor(sol_colrs[0], sol_colrs[1],
                                                                                           sol_colrs[2])
                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.name = self.font_family
                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.bold = self.bold
                slide2_table.cell(i, 1).text_frame.paragraphs[0].font.italic = self.italic
                slide2_table.first_row = False

                if (self.mode == 'double'):
                    slide2_table.columns[2].width = Inches(1.5)
                    slide2_table.columns[3].width = Inches(1.5)
                    try:

                        text_word5 = str(each[1][i + rows].scrambled)
                        text_word6 = str(each[1][i + rows].solution)
                        if self.upper:
                            text_word5 = text_word5.upper()
                            text_word6 = text_word6.upper()
                        if self.lower:
                            text_word5 = text_word5.lower()
                            text_word6 = text_word6.lower()
                        slide2_table.cell(i, 2).text = text_word5
                        slide2_table.cell(i, 3).text = text_word6
                    except:
                        slide2_table.cell(i, 2).text = ''
                        slide2_table.cell(i, 3).text = ''
                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.color.rgb = RGBColor(colrs[0], colrs[1],
                                                                                               colrs[2])
                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.name = self.font_family
                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.bold = self.bold
                    slide2_table.cell(i, 2).text_frame.paragraphs[0].font.italic = self.italic

                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.color.rgb = RGBColor(sol_colrs[0],
                                                                                               sol_colrs[1],
                                                                                               sol_colrs[2])
                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.size = Pt(dynamic_size)
                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.name = self.font_family
                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.bold = self.bold
                    slide2_table.cell(i, 3).text_frame.paragraphs[0].font.italic = self.italic

        output_name = f'{self.output_folder}{self.mode}_slides.pptx'
        print('before saving as :', output_name)

        if self.add_custom_filename:
            if str(self.custom_filename).endswith('.pptx'):
                output_name = f"{self.output_folder}/{self.custom_filename}"
            else:
                output_name = f"{self.output_folder}/{self.custom_filename}.pptx"

        print('saving as :', output_name)
        check_folder(self.output_folder)
        prs.save(output_name)
        self.logger.log('Done ✓')