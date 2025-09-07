from tools.crossword.crossword import CrossWord

from lib.helpers import *

from tools.crossword.Warnings import Warnings as w

from docx.oxml.shared import OxmlElement

class word:
    def __init__(self,_word,index=None):
        self.index = index
        self.question = _word[0]
        self.word = _word[1]


class Generate_cross:
    def __init__(self,file_csv,dict_content_gui, window:sg.Window, key_log:str):
        self.file = file_csv
        self.max = 20
        self.words = []
        self.titles = []
        self.finished_slides = []
        self.cross_batch = [] # for at the end solution
        self.cannot_edit = []
        self.DB_QA = {}
        self.CHeight = int(20)
        self.CWidth = int(20)
        self.title_font_size = 40
        self.others_font_size = 20
        self.tries_by_grid = 2500
        self.BlackFill = False
        self.words_same_page = False
        self.add_titles = False
        self.bold = False
        self.italic = False
        self.lower = False
        self.ignore_warning_amount = False
        self.font_name = 'Calibri'
        self.font_color = RGBColor(255,0,0)
        self.presentation = Presentation()
        self._width = 12
        self._height = 15
        self.style_no_blackfill_id = '{5940675A-B579-460E-94D1-54222C63F5DA}'
        self.style_blackfill_id = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'
        self.presentation.slide_width = Inches(self._width)
        self.presentation.slide_height = Inches(self._height)

        self.layout = self.presentation.slide_masters[0].slide_layouts[6]
        self.output_folder = 'output/crossword/'

        self.Left = 1
        self.Top = 1.5
        self.Width = self._width - self.Left*2
        self.Height = self._height - self.Top*2

        self.logger = Logger(window, key_log)
        self.logger.clear_text('Starting Crossword Generator')

        if(bool(dict_content_gui)):
            self.update_settings(dict_content_gui)
        self.parse_file_csv()

        iter = 1

        # TODO: delete this
        # self.finished_slides = self.finished_slides[:1]

        sys.stdout = self.logger
        for batch in tqdm.tqdm(self.finished_slides,desc='> Generating Crosswords',unit='crossword', file=sys.stdout, ascii=False):
            unique_board = random.randint(0, 9)
            title_of_batch = batch[0]
            questions_of_batch = [x.question for x in batch[1]]
            words_of_batch = [x.word for x in batch[1]]

            for q_a in batch[1]:
                if q_a.word not in self.DB_QA:
                    self.DB_QA[q_a.word] = (q_a.question,None,q_a.index)        #question,V(DOWN)/H(ACROSS)

            for i in range(0, 10):
                if i == unique_board:
                    slide_empty = self.presentation.slides.add_slide(self.layout)
                    slide_question = None
                    if not self.words_same_page:
                        slide_question = self.presentation.slides.add_slide(self.layout)
                        if self.add_titles:
                            slide_question.shapes.title.text = str(title_of_batch + ' (questions)')
                            slide_question.shapes.title.text_frame.paragraphs[0].font.size = Pt(self.title_font_size)
                            self.center_title(slide_question)

                    if self.add_titles:
                        slide_empty.shapes.title.text = str(title_of_batch)
                        slide_empty.shapes.title.text_frame.paragraphs[0].font
                        slide_empty.shapes.title.text_frame.paragraphs[0].font.size = Pt(self.title_font_size)
                        self.center_title(slide_empty)

                    cross_word = None

                    cross_word = CrossWord(self.CWidth, self.CHeight, words=words_of_batch,DB=self.DB_QA,attempts=self.tries_by_grid,left_todo=iter,total_todo=len(self.finished_slides))
                    cross_word.creat_crossword_board()

                    # fix the numbering system of the words that were able to fit in
                    self.fix_numbering(cross_word)
                    _continue = True
                    _continue = self.warning_amount(cross_word)

                    while not _continue:
                        # user said try again
                        cross_word = CrossWord(self.CWidth, self.CHeight, words=words_of_batch, DB=self.DB_QA,
                                               attempts=self.tries_by_grid,left_todo=iter,total_todo=len(self.finished_slides))
                        cross_word.creat_crossword_board()
                        self.fix_numbering(cross_word)
                        _continue = self.warning_amount(cross_word)


                    self.cross_batch.append(cross_word)

                    #updating the word direction in db
                    for active_word in cross_word.ative_words:
                        if active_word[0] in self.DB_QA:
                            self.DB_QA[active_word[0]] = (self.DB_QA[active_word[0]][0],active_word[1].direction,self.DB_QA[active_word[0]][2])

                    shape = slide_empty.shapes.add_table(self.CWidth, self.CHeight, Inches(self.Left), Inches(self.Top), Inches(self.Width-3), Inches(self.Height-6))
                    tbl = shape._element.graphic.graphicData.tbl

                    tbl[0][-1].text = self.style_no_blackfill_id if not self.BlackFill else self.style_blackfill_id

                    run_fix = []

                    # c = 0
                    for i in range(self.CWidth):
                        for j in range(self.CHeight):
                            shape.table.columns[j].width = Inches(.50)


                            if cross_word.grid[i][j] == "":
                                pass

                            else:
                                if self.lower:
                                    cross_word.grid[i][j] = cross_word.grid[i][j].lower()
                                else:
                                    cross_word.grid[i][j] = cross_word.grid[i][j].upper()

                                is_first = self.is_first_letter(cross_word.grid[i][j])
                                if is_first[0]:
                                    paragraph = shape.table.cell(i, j).text_frame.paragraphs[0]

                                    #Add superscript index of question if the solve slide
                                    run = paragraph.add_run()
                                    run.text = str(is_first[1])
                                    run.font._element.set('baseline','45000')
                                    shape.table.cell(i, j).margin_left = Inches(-.2)
                                    shape.table.cell(i, j).margin_top = Inches(0)
                                    run.font.name = self.font_name
                                    run.font.size = Pt(self.others_font_size-2)
                                    run_fix.append(run)


                                else:
                                    #shape.table.cell(i, j).text = cross_word.grid[i][j]
                                    shape.table.cell(i, j).text = ' '

                                shape.table.cell(i, j).text_frame.paragraphs[0].font.size = Pt(self.others_font_size)
                                shape.table.cell(i, j).text_frame.paragraphs[0].font.bold = self.bold
                                shape.table.cell(i, j).text_frame.paragraphs[0].font.italic = self.italic
                                shape.table.cell(i, j).text_frame.paragraphs[0].font.name = self.font_name
                                shape.table.cell(i, j).text_frame.paragraphs[0].font.color.rgb = self.font_color



                            shape.table.cell(i, j).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
                            shape.table.cell(i, j).vertical_anchor = MSO_ANCHOR.MIDDLE
                            shape.table.cell(i, j).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
                    for _run in run_fix:
                        _run.font.color.rgb = RGBColor(0, 0, 0)
                        _run.font.bold = False

                    # question table - debugging
                    if not self.words_same_page:

                        cols = 2
                        across = [x for x in self.DB_QA.values() if x[1] == 'H']
                        down = [x for x in self.DB_QA.values() if x[1] == 'V']
                        rows = max(len(across), len(down)) + 1


                        shape_question = slide_question.shapes.add_table(rows, cols, Inches(1), Inches(2), Inches(4), Inches(1.5))
                        shape_question.name = 'question_table'
                        self.cannot_edit.append(shape_question.name)
                        tbl = shape_question._element.graphic.graphicData.tbl

                        tbl[0][-1].text = self.style_no_blackfill_id if not self.BlackFill else self.style_blackfill_id

                        for i in range(rows):
                            shape_question.table.columns[0].width = Inches(5)
                            shape_question.table.columns[1].width = Inches(5)

                            if(i == 0):
                                # V(DOWN)/H(ACROSS)
                                col1 = 'ACROSS'
                                col2 = 'DOWN'
                                if self.lower:
                                    col1, col2 = 'across','down'
                                shape_question.table.cell(0, 0).text = col1
                                shape_question.table.cell(0, 1).text = col2
                                self.format_cells(shape_question,0,0)
                                self.format_cells(shape_question, 0, 1)
                                shape_question.table.cell(0, 0).text_frame.paragraphs[0].font.size = Pt(self.others_font_size-2)
                                shape_question.table.cell(0, 0).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
                                shape_question.table.cell(0, 0).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
                                shape_question.table.cell(0, 0).text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE

                                shape_question.table.cell(0, 1).text_frame.paragraphs[0].font.size = Pt(self.others_font_size-2)
                                shape_question.table.cell(0, 1).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
                                shape_question.table.cell(0, 1).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
                                shape_question.table.cell(0, 1).text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE

                            else:

                                for a in range(len(across)):
                                    shape_question.table.cell(a+1, 0).text = str(across[a][2]) + ') ' + across[a][0]

                                    self.format_cells(shape_question, a+1, 0)
                                    shape_question.table.cell(a+1, 0).text_frame.paragraphs[0].font.size = Pt(self.others_font_size-2)
                                    shape_question.table.cell(a+1, 0).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
                                    shape_question.table.cell(a+1, 1).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT


                                for d in range(len(down)):
                                    shape_question.table.cell(d+1, 1).text = str(down[d][2]) + ') ' + down[d][0]
                                    self.format_cells(shape_question, d+1, 1)
                                    shape_question.table.cell(d+1, 1).text_frame.paragraphs[0].font.size = Pt(self.others_font_size-2)

                                    shape_question.table.cell(d+1, 0).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
                                    shape_question.table.cell(d+1, 1).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT

                                across.clear()
                                down.clear()
                                self.DB_QA.clear()
                                break

                            shape_question.table.first_row = False

                        ## Debugging
                    else:
                        #words on the same page
                        cols = 2

                        across = [x for x in self.DB_QA.values() if x[1] == 'H']
                        down = [x for x in self.DB_QA.values() if x[1] == 'V']
                        rows = max(len(across),len(down)) + 1

                        dyn_height = (self.Height - 6) + 1.5 + 2

                        shape_question = slide_empty.shapes.add_table(rows, cols, Inches(1), Inches(dyn_height), Inches(4),Inches(1.5))

                        shape_question.name = 'question_table'
                        self.cannot_edit.append(shape_question.name)
                        tbl = shape_question._element.graphic.graphicData.tbl

                        tbl[0][-1].text = self.style_no_blackfill_id if not self.BlackFill else self.style_blackfill_id

                        for i in range(rows):
                            shape_question.table.columns[0].width = Inches(5)
                            shape_question.table.columns[1].width = Inches(5)

                            if (i == 0):
                                # V(DOWN)/H(ACROSS)
                                col1 = 'ACROSS'
                                col2 = 'DOWN'
                                if self.lower:
                                    col1, col2 = 'across', 'down'
                                shape_question.table.cell(0, 0).text = col1
                                shape_question.table.cell(0, 1).text = col2
                                self.format_cells(shape_question, 0, 0)
                                self.format_cells(shape_question, 0, 1)
                                shape_question.table.cell(0, 0).text_frame.paragraphs[0].font.size = Pt(self.others_font_size+2)
                                shape_question.table.cell(0, 0).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

                                shape_question.table.cell(0, 1).text_frame.paragraphs[0].font.size = Pt(self.others_font_size+2)
                                shape_question.table.cell(0, 1).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

                            else:
                                self.logger.log(f'across: {len(across)} | down: {len(down)} | total rows: {rows}')
                                for a in range(len(across)):
                                    shape_question.table.cell(a + 1, 0).text = str(across[a][2]) + ') ' + across[a][0]
                                    self.format_cells(shape_question, a + 1, 0)

                                for d in range(len(down)):
                                    shape_question.table.cell(d + 1, 1).text = str(down[d][2]) + ') ' + down[d][0]
                                    self.format_cells(shape_question, d + 1, 1)

                                across.clear()
                                down.clear()
                                self.DB_QA.clear()
                                break

                            shape_question.table.first_row = False
                        pass
                    break
            iter+=1
        sys.stdout = sys.__stdout__
        self.logger.log('Loading the solution slides. (please wait ...)')
        # solutions to be added at the end
        iter2 = 0

        sys.stdout = self.logger
        for batch in tqdm.tqdm(self.finished_slides, desc='> Generating Crosswords Solutions',unit='crossword', file=sys.stdout, ascii=False):
            unique_board = random.randint(0, 9)
            title_of_batch = batch[0]

            for q_a in batch[1]:
                if q_a.word not in self.DB_QA:
                    self.DB_QA[q_a.word] = (q_a.question, None, q_a.index)  # question,V(DOWN)/H(ACROSS)

            for i in range(0, 10):
                if i == unique_board:
                    slide_solution = self.presentation.slides.add_slide(self.layout)

                    if self.add_titles:
                        slide_solution.shapes.title.text = str(title_of_batch + ' (solution)')
                        slide_solution.shapes.title.text_frame.paragraphs[0].font.size = Pt(self.title_font_size)
                        self.center_title(slide_solution)

                    # fix the numbering system of the words that were able to fit in
                    self.fix_numbering(self.cross_batch[iter2])

                    #updating the word direction in db
                    for active_word in self.cross_batch[iter2].ative_words:
                        if active_word[0].lower() in self.DB_QA:
                            self.DB_QA[active_word[0]] = (self.DB_QA[active_word[0]][0],active_word[1].direction,self.DB_QA[active_word[0]][2])

                    shape_solution = slide_solution.shapes.add_table(self.CWidth, self.CHeight, Inches(self.Left), Inches(self.Top), Inches(self.Width), Inches(self.Height))
                    #shape_stacked = slide_solution.shapes.add_table(self.CWidth, self.CHeight, Inches(self.Left), Inches(self.Top), Inches(self.Width), Inches(self.Height))
                    #shape_stacked.name = 'stacked_table'
                    #self.cannot_edit.append(shape_stacked.name)
                    tbl_solution = shape_solution._element.graphic.graphicData.tbl
                    #tbl_stacked = shape_stacked._element.graphic.graphicData.tbl


                    tbl_solution[0][-1].text = self.style_no_blackfill_id if not self.BlackFill else self.style_blackfill_id
                    # tbl_stacked[0][-1].text = self.style_no_blackfill_id if not self.BlackFill else self.style_blackfill_id

                    run_fix = []

                    # c = 0
                    for i in range(self.CWidth):
                        for j in range(self.CHeight):

                            shape_solution.table.columns[j].width = Inches(.50)
                            #shape_stacked.table.columns[j].width = Inches(.50)

                            if self.cross_batch[iter2].grid[i][j] == "":
                                shape_solution.table.cell(i, j).text == ""
                                #shape_stacked.table.cell(i, j).text == ""

                            else:
                                if self.lower:
                                    self.cross_batch[iter2].grid[i][j] = self.cross_batch[iter2].grid[i][j].lower()
                                else:
                                    self.cross_batch[iter2].grid[i][j] = self.cross_batch[iter2].grid[i][j].upper()

                                is_first = self.is_first_letter(self.cross_batch[iter2].grid[i][j])
                                if is_first[0]:
                                    paragraph_solution = shape_solution.table.cell(i, j).text_frame.paragraphs[0]
                                    shape_solution.table.cell(i, j).vertical_anchor = MSO_ANCHOR.BOTTOM

                                    shape_solution.table.cell(i, j).text_frame.add_paragraph()
                                    paragraph_solution2 = shape_solution.table.cell(i, j).text_frame.paragraphs[1]

                                    #paragraph_stacked = shape_stacked.table.cell(i, j).text_frame.paragraphs[0]


                                    #Add superscript index of question in the solution slide
                                    run1 = paragraph_solution2.add_run()
                                    run1.text = str(is_first[1])
                                    run1.font._element.set('baseline', '180000')
                                    run1.font.name = self.font_name
                                    run1.font.size = Pt(self.others_font_size-2)

                                    run_fix.append(run1)

                                    #Add first letter in the same cell of the index
                                    run2 = paragraph_solution.add_run()
                                    run2.text = [char for char in self.cross_batch[iter2].grid[i][j]][0]
                                    run2.font.bold = self.bold
                                    run2.font.size = Pt(self.others_font_size)
                                    run2.font.italic = self.italic
                                    run2.font.name = self.font_name
                                    run2.font.color.rgb = self.font_color

                                else:
                                    #shape.table.cell(i, j).text = self.cross_batch[iter2].grid[i][j]
                                    shape_solution.table.cell(i, j).text = self.cross_batch[iter2].grid[i][j]
                                    shape_solution.table.cell(i, j).vertical_anchor = MSO_ANCHOR.TOP

                                shape_solution.table.cell(i, j).text_frame.paragraphs[0].font.size = Pt(self.others_font_size)
                                shape_solution.table.cell(i, j).text_frame.paragraphs[0].font.bold = self.bold
                                shape_solution.table.cell(i, j).text_frame.paragraphs[0].font.italic = self.italic
                                shape_solution.table.cell(i, j).text_frame.paragraphs[0].font.name = self.font_name
                                shape_solution.table.cell(i, j).text_frame.paragraphs[0].font.color.rgb = self.font_color
                                shape_solution.table.cell(i, j).margin_left = Inches(.15)

                            shape_solution.table.cell(i, j).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
                            #shape_stacked.table.cell(i, j).text_frame.auto_size = MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT


                    for _run in run_fix:
                        _run.font.color.rgb = RGBColor(0, 0, 0)
                        _run.font.bold = False

                    break
            iter2 +=1
        sys.stdout = sys.__stdout__

        if self.BlackFill == False:
            for slide in self.presentation.slides:
                for shape in slide.shapes:
                    if shape.has_table:
                        for i, cell in enumerate(shape.table.iter_cells()):
                            self.set_cell_border(cell)

            # remove borders if the cell is empty and nighbour cell is empty
            for slide in self.presentation.slides:
                for shape in slide.shapes:
                    if shape.has_table:
                        for i, row in enumerate(shape.table.rows):
                            for j, cell in enumerate(row.cells):
                                if not cell.text:
                                    tc = cell._tc
                                    tcPr = tc.get_or_add_tcPr()
                                    for tag in self.get_nighbours(shape.table, i, j):
                                        for e in tcPr.getchildren():
                                            if tag in str(e.tag):
                                                tcPr.remove(e)

            # remove empty table borders
            for slide in self.presentation.slides:
                for shape in slide.shapes:
                    if shape.has_table == True:
                        n_rows = len(shape.table.rows)
                        n_cols = len(shape.table.columns)
                        self.check_table_borders(shape.table.rows[0].cells, 'lnT')
                        self.check_table_borders(shape.table.rows[n_rows - 1].cells, 'lnB')
                        self.check_table_borders([self.get_cell(shape.table, i, 0) for i in range(n_rows)], 'lnL')
                        self.check_table_borders([self.get_cell(shape.table, i, n_cols - 1) for i in range(n_rows)], 'lnR')
        else:
            table_list = list()

            for slide in self.presentation.slides:
                for shape in slide.shapes:
                    if shape.has_table and shape.name not in self.cannot_edit:
                        table = shape.table
                        #print(table.cell,shape.shape_id,shape.name)
                        table_list.append(table)

                        for cell in table.iter_cells():
                            if cell.text == "":
                                cell.fill.solid()
                                cell.fill.fore_color.rgb = RGBColor(0, 0, 0)
                        for i, cell in enumerate(shape.table.iter_cells()):
                            self.set_cell_border(cell)

        self.logger.log('Saving the file...')

        check_folder(self.output_folder)
        file_name = str(str(self.file)[0:len(self.file)-4]).strip().split('/')[-1]
        self.presentation.save(f"{self.output_folder}{file_name}.pptx")
        
        self.logger.log('Done ✓')

    def SubElement(self,parent, tagname, **kwargs):
        element = OxmlElement(tagname)
        element.attrib.update(kwargs)
        parent.append(element)
        return element


    def set_cell_border(self,cell):
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        for lines in ['a:lnL', 'a:lnR', 'a:lnT', 'a:lnB']:
            # Every time before a node is inserted, the nodes with the same tag should be removed.
            tag = lines.split(":")[-1]
            for e in tcPr.getchildren():
                if tag in str(e.tag):
                    tcPr.remove(e)

            ln = self.SubElement(tcPr, lines)
            solidFill = self.SubElement(ln, 'a:solidFill')
            srgbClr = self.SubElement(solidFill, 'a:schemeClr', val='tx1')


    def get_cell(self,table, i, j):
        try:
            return table.cell(i, j)
        except Exception as e:
            return


    def get_nighbours(self,table, i, j):
        res = []
        d = {(1, 0): 'lnB', (-1, 0): 'lnT', (0, 1): 'lnR', (0, -1): 'lnL'}
        for (di, dj), direction in d.items():
            if i+di >= 0 and j+dj >= 0:
                if cell := self.get_cell(table, i+di, j+dj):
                    if not cell.text:
                        res.append(direction)
        return res

    def check_table_borders(self,cells, direction):
        for cell in cells:
            if not cell.text:
                tc = cell._tc
                tcPr = tc.get_or_add_tcPr()
                for e in tcPr.getchildren():
                    if direction in str(e.tag):
                        tcPr.remove(e)

    def parse_file_csv(self):
        row_count = 1
        with open(self.file, mode='r', encoding='utf-8-sig') as file_obj:
            reader_obj = csv.reader(file_obj,delimiter='|')
            slide = None
            last_title = ""
            for row_ in reader_obj:
                row = list(filter(None, row_))
                if len(row) not in [2,3]:
                    sys.exit(f'Error occured at the following line ({row_count}): {"".join(row)}\nPlease fix it before continuing. The formatting it accepts is the following (question|answer|slide title if any).\nIf there are more \'|\' it will cause errors.')

                question = row[0].strip()
                answer = row[1].strip()
                title = None

                try:
                    title = row[2].strip()
                except:
                    pass


                if title == None:  # if it is NOT a slide
                    #question = line[:-1].split('|')[0].split(':')
                    #stripped_question = [s.strip() for s in question]
                    self.words.append(word([question,answer]))
                else:  # if it is a slide
                    #question = line.split('|')[0].split(':')
                    #stripped_question = [s.strip() for s in question]
                    #slide = line.split('|')[2].strip()
                    last_title = title
                    self.words.append(word([question,answer]))
                    self.titles.append(title)
                row_count += 1
            leftover = len(self.words) - (len(self.titles) * self.max)
            slide_c = 2
            while (leftover > 0):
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
                    if (len(pushingP) == self.max):
                        # print('\t-> adding new node:',prev_title,F"({len(pushingP)}) =",pushingP)
                        self.finished_slides.append((prev_title, pushingP))
                        pushingP = []
                        self.words = self.words[self.max:]
                except:
                    if (len(self.words) != 0):
                        # print('\t-> adding new node:', prev_title, F"({len(pushingP)}) =", pushingP)
                        self.finished_slides.append((prev_title, self.words))
                        pushingP = []
                        self.words = self.words[self.max:]

        index = 1
        for i in range(len(self.finished_slides)):
            for each in self.finished_slides[i][1]:
                each.index = int(index)
                index += 1
            index = 1

        # clearing old data
        self.titles.clear()

    def update_settings(self,d):
        #'-margin_size-': '0.75'}

        # only filled = blackfill is False & show all = blackfill is True
        if d['-grids_option-'] == 'only filled':
            self.BlackFill = False
        if d['-grids_option-'] == 'show all':
            self.BlackFill = True

        self.max = int(d['-words_number-'])
        self.file = d['-file_path_wordlist-']
        self.title_font_size = int(d['-title_font_size-'])
        self.others_font_size = int(d['-other_font_size-'])
        self.CWidth = int(d['-rows_number-'])
        self.CHeight = int(d['-columns_number-'])
        self.font_name = d['-fonts-']
        self.tries_by_grid = int(d['-tries_by_grid-'])
        if d['-bold-']:
            self.bold = True
        else:
            self.bold = False
        if d['-italic-']:
            self.italic = True
        else:
            self.italic = False
        if d['-lower_case-']:
            self.lower = True
        else:
            self.lower = False
        if d['-hide_titles-']:
            self.layout = self.presentation.slide_masters[0].slide_layouts[6]
            self.add_titles = False
        else:
            self.add_titles = True
            self.layout = self.presentation.slide_layouts[5]
            self.Left = (0 + Inches(1.5))
            self.Width = (self.presentation.slide_width - (self.Left * 2))
        if d['-words_in_same_page-']:
            self.words_same_page = True
        else:
            self.words_same_page = False
        try:
            r = hex_to_rgb(d['-set_line_color-'])
            self.font_color = RGBColor(r[0],r[1],r[2])
        except:
            pass

        if d['-add_margins-']:
            val = str(d['-margin_size-']).split(',')
            self.Left = float(val[0])
            self.Top = float(val[1])

        if d['-no_warnings-']:
            self.ignore_warning_amount = True


    def split(self,amount,n):
        components = []
        if (amount < n):
            components.append(amount)
            return components
        elif (amount % n == 0):
            for i in range(n):
                components.append(amount // n)
                return components
        else:
            zp = n - (amount % n)
            pp = amount // n
            for i in range(n):
                if (i >= zp):
                    components.append(pp + 1)
                else:
                    components.append(pp)
            return components

    def split_questions(self,arr, size):
        arrs = []
        while len(arr) > size:
            pice = arr[:size]
            arrs.append(pice)
            arr = arr[size:]
        arrs.append(arr)
        return arrs


    def is_first_letter(self,word):
        chk = word.split('_')

        if int(len(chk)) == 2:
            return (True,chk[1])
        return (False,-1)

    def format_cells(self,shape_custom,x,y):
        shape_custom.table.cell(x, y).text_frame.paragraphs[0].font.size = Pt(self.others_font_size)
        shape_custom.table.cell(x, y).text_frame.paragraphs[0].font.bold = self.bold
        shape_custom.table.cell(x, y).text_frame.paragraphs[0].font.italic = self.italic
        shape_custom.table.cell(x, y).text_frame.paragraphs[0].font.name = self.font_name
        shape_custom.table.cell(x, y).text_frame.paragraphs[0].font.color.rgb = self.font_color

    def fix_numbering(self,cr):
        new_index = 1
        for w in cr.ative_words:
            new_word = list(cr.DB[w[0]])
            new_word[2] = new_index
            cr.DB[w[0]] = tuple(new_word)
            new_index += 1
        return True

    def center_title(self,slide):
        for _shape in slide.placeholders:
            name_raw = str(_shape.name).split()
            index = None
            if(name_raw[0].lower()) == 'title':
                index = int(_shape.placeholder_format.idx)

            placeholder_title = slide.placeholders[index]
            placeholder_title.left = Inches(abs((self._width / 2)-5))
            placeholder_title.width = Inches(self._width-2)
            placeholder_title.height = Inches(1)
            placeholder_title.top = Inches(.5)

    def warning_amount(self,crossw):
        totalwords = len(crossw.words)
        words_that_fit = len(crossw.ative_words)
        #print(words_that_fit,totalwords)
        if words_that_fit < totalwords and not self.ignore_warning_amount:
            k = w()
            d = k.warning(f'It was only able to fit {words_that_fit} out of {totalwords} words.')
            if d == '-ignore_all-':
                self.ignore_warning_amount = True

            if d == '-try_again-':
                return False

            return True
        return True

if __name__ == "__main__":
    g = Generate_cross('wordlist.csv')
