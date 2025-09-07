from lib.helpers import *

from pptx.oxml.xmlchemy import OxmlElement #luke
from math import cos, radians, sqrt #luke

from tools.word_search.seach_word_algorithm import generate_grid as gen

from tools.word_search.helpers import *

class Search_Word:
    def __init__(self,content_windows:dict,presentation:Presentation(), window:sg.Window, key_log:str):

        self.d = Default_slide_values(content_windows['-format_display_option-'])

        # Main settings
        self.content_windows = content_windows

        self.colors = [hex_to_rgb(content_windows['-default_colors-'][0]),
                       hex_to_rgb(content_windows['-default_colors-'][1]),
                       hex_to_rgb(content_windows['-default_colors-'][2]),
                       ] #(Grids letters font features,Circling word colour,Highlight word colour) # [flff color, cw color,hw color]

        self.file_path_wordlist = content_windows['-file_path_wordlist-']

        self.font = content_windows['-font_style-']
        self.font_size = content_windows['-font_size-']
        self.header_font_size = content_windows['-header_font_size-']
        self.words_font_size = content_windows['-words_font_size-']
        self.bold = content_windows['-bold-']
        self.italic = content_windows['-italic-']
        self.lower_case = content_windows['-lower_case-']                           # default is uppercase
        self.words_count = content_windows['-words_count-']
        self.sort_words = content_windows['-sort_words-']
        self.filename = content_windows['-save_filename-']

        self.rows_count = content_windows['-rows_count-']
        self.columns_count = content_windows['-columns_count-']
        self.try_attempts = int(content_windows['-try_attempts-'])                       # if algorithm is good, this will be removed

        self.control_directions = content_windows['-control_directions-']           # if true, look at checks
        self.checks = []
        for k,v in content_windows.items():
            if str(k).startswith('-check_'):
                self.checks.append(content_windows[k])
        self.allowed_dirs = self.convert_to_dirs(self.checks)

        self.show_none = content_windows['-show_none-']
        self.show_gridlines = content_windows['-show_gridlines-']
        self.show_outlines = content_windows['-show_outlines-']
        self.use_questions = content_windows['-use_questions-']

        self.add_margins = content_windows['-add_margins-']
        self.margin_size = content_windows['-margin_size-']

        self.solution_option = content_windows['-solution_option-']                 # ['Show only correct cells', 'Circling correct words', 'Highlight correct cells']
        self.circle_thickness = int(content_windows['-circle_thickness-'])

        self.show_titles = content_windows['-show_titles-']
        self.state_wordlist_option = content_windows['-state_wordlist_option-']     # ['No', 'On solution pages', 'On all pages']

        self.display_option = content_windows['-display_option-']                   # ['In a table', 'Seperated by commas']
        self.alignment_option = str(content_windows['-alignment_option-']).lower()               # ['Left', 'Right', 'Centre']
        self.order_option = content_windows['-order_option-']                       # ['Down, then across', 'Across, then down']
        self.font_case_option = str(content_windows['-font_case_option-']).lower()               # ['No changes', 'All lower case', 'All upper case']
        self.column_number_option = content_windows['-column_number_option-']       # ['Force to 1', 'Force to 2', 'Force to 3', 'Force to 4']
        self.add_gap = content_windows['-add_gap-']
        self.gap_inches = content_windows['-gap_inches-']
        self.minimize_space = content_windows['-minimize_space-']

        self.format_display_option = content_windows['-format_display_option-']     # ['1 grid format', '1 grid + hints format', 'Double squa. format - 2 grid', 'Double rect. format - 2 grid', 'Double squa. format - 1 grid', 'Double rect. format - 1 grid']

        self.do_shuffle = content_windows['-do_shuffle-']
        self.skip_grid_not_fit = content_windows['-skip_grid_not_fit-']
        self.use_more_than_once = content_windows['-use_more_than_once-']

        # Other settings
        self.lower_alphabet = string.ascii_lowercase
        self.upper_alphabet = string.ascii_uppercase
        self.all_alphabet = string.ascii_letters

        self.presentation = presentation
        self.WIDTH = self.d.width
        self.HEIGHT = self.d.height
        self.LEFT = 1.5
        self.TOP = 1.5
        self.presentation.slide_width = Inches(self.WIDTH)
        self.presentation.slide_height = Inches(self.HEIGHT)

        self.style_id = '{5940675A-B579-460E-94D1-54222C63F5DA}'

        self.sol_database = [] #list of Solution objects
        self.layout = None
        self.only_gridlines = False
        self.only_outlines = False
        self.update_settings()
        self.word_db = []
        
        self.util_id = 0
        self.logger = Logger(window, key_log)
    def convert_to_dirs(self, checks):
        all_dirs = []
        checks_db = {
            'LEFT_UP' : 0,
            'UP' : 1,
            'RIGHT_UP' : 2,

            'LEFT' : 3,
            'RIGHT' : 4,

            'LEFT_DOWN': 5,
            'DOWN' : 6,
            'RIGHT_DOWN' : 7,
        }

        for dir in checks_db:
            if checks[checks_db[dir]]:
                all_dirs.append(dir)

        return all_dirs

    def SubElement(self,parent, tagname, **kwargs):
        element = OxmlElement(tagname)
        element.attrib.update(kwargs)
        parent.append(element)
        return element

    def set_cell_border(self, cell, option='none' ):
        if option == 'none':
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            for lines in ['a:lnL', 'a:lnR', 'a:lnT', 'a:lnB']:
                # Every time before a node is inserted, the nodes with the same tag should be removed.
                tag = lines.split(":")[-1]
                for e in tcPr.getchildren():
                    if tag in str(e.tag):
                        tcPr.remove(e)

                ln = self.SubElement(tcPr, lines)
                solidFill = self.SubElement(ln, 'a:None')
                srgbClr = self.SubElement(solidFill, 'a:schemeClr', val='tx1')


    def update_settings(self):
        if self.show_titles:
            self.layout = self.presentation.slide_layouts[5]
        else:
            self.layout = self.presentation.slide_masters[0].slide_layouts[6]

        if self.show_none:
            self.only_gridlines = False
            self.only_gridlines = False

        elif self.show_gridlines:
            self.only_gridlines = True
            self.only_outlines = False
            self.style_id = '{5940675A-B579-460E-94D1-54222C63F5DA}'

        elif self.show_outlines:
            self.only_gridlines = False
            self.only_outlines = True
            self.style_id = '{5940675A-B579-460E-94D1-54222C63F5DA}'


    def post_functions(self):
        if self.only_gridlines:
            pass

        elif self.only_outlines:
            for slide in self.presentation.slides:
                for shape in slide.shapes:
                    if shape.has_table:
                        for row_idx, row in enumerate(shape.table.rows):
                            for col_idx, cell in enumerate(row.cells):
                                if row_idx == 0 or col_idx == 0 or row_idx == (self.rows_count-1) or col_idx == (self.rows_count-1):
                                    continue
                                self.set_cell_border(cell)
        else:
            for slide in self.presentation.slides:
                for shape in slide.shapes:
                    if shape.has_table:
                        for i, cell in enumerate(shape.table.iter_cells()):
                            self.set_cell_border(cell)


    def center_title(self,slide,customname='None'):
        for _shape in slide.placeholders:
            name_raw = str(_shape.name).split()
            index = None
            if(name_raw[0].lower()) in ['title',customname] :
                index = int(_shape.placeholder_format.idx)

            placeholder_title = slide.placeholders[index]
            placeholder_title.left = Inches(1)
            placeholder_title.width = Inches(self.WIDTH-2)
            placeholder_title.height = Inches(1)
            placeholder_title.top = Inches(.5)

    def center_table(self,table_obj,table_width,move_left=0):
        #print(self.WIDTH,'-',table_width,'=',self.WIDTH-table_width,'/2 =',(self.WIDTH-table_width)/2)
        table_obj.left = Inches(((self.WIDTH-table_width)/2)+move_left)
        return (self.WIDTH-table_width) - (((self.WIDTH-table_width)/2)+move_left)

    def get_dimensions(self,type_slide):
        if self.rows_count > 30 or self.columns_count > 30:
            sys.exit('words and columns max 30x30 for 1 grids mode')

        if type_slide == '1 grid format' or type_slide == '1 grid + hints format':
            self.resize_dyn = 2
            if self.rows_count > 30 or self.columns_count > 30:
                self.resize_dyn = 3

        if type_slide in ['Double rect. format - 2 grid','Double squa. format - 2 grid','Double rect. format - 1 grid','Double squa. format - 1 grid']:
            if self.rows_count > 20 or self.columns_count > 20:
                sys.exit('words and columns max 20x20 for 2 grids mode')
            if self.rows_count <= 15 and self.columns_count < 15:
                self.resize_dyn = 2
            else:
                self.resize_dyn = 3

    def getWidthAndHeight(self,grid,rows,columns):
        total_width_table = 0
        total_height_table = 0
        for i in range(rows):
            for j in range(columns):
                total_width_table += grid.table.columns[j].width.inches
                total_height_table += grid.table.rows[i].height.inches

        total_width_table = total_width_table / rows
        total_height_table = total_height_table / columns

        return (total_width_table, total_height_table)


    def resize_table(self,rows,columns,grid,increase=0,decrease=0):
        total_width_table = 0
        total_height_table = 0
        rectangle = 0
        if self.d.isRectangle:
            rectangle = 0
        for i in range(rows):
            for j in range(columns):

                grid.table.columns[j].width = Emu(1000000 / (self.resize_dyn + increase + decrease + rectangle))
                grid.table.rows[i].height = Emu(1000000 / (self.resize_dyn + increase + decrease + rectangle))

                total_width_table += grid.table.columns[j].width.inches
                total_height_table += grid.table.rows[i].height.inches

        total_width_table = total_width_table / rows
        total_height_table = total_height_table/columns

        return (total_width_table,total_height_table)

    def increase_table(self,grid,rows,columns,_from,_to):
        decrease = .05
        while _from < _to:
            _from = self.resize_table(rows,columns,grid=grid,decrease=decrease)[0]
            decrease -= .05

        for i in range(rows):
            for j in range(columns):
                grid.table.rows[i].height = Emu(1000000 / 2)

    def getRowsQuestions(self,temp):
        rows_questions = 0
        while len(temp) > 4:
            temp = temp[:len(temp) - 4]
            rows_questions += 1
        if len(temp) != 0:
            rows_questions += 1
        return rows_questions

    def fill_grid(self,grid,rows,columns,full_grid,sol_grid,isSol=False,total_width=0,slide=None):
        values_txt = []
        for i in range(rows):
            for j in range(columns):

                if isSol==False:
                    grid.table.cell(i, j).text = full_grid[i][j]
                    grid.table.cell(i, j).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
                    self.format_cells(grid, i, j)

                else:
                    if self.solution_option == 'Show only correct cells':
                        grid.table.cell(i, j).text = sol_grid[i][j]
                        grid.table.cell(i, j).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
                        self.format_cells(grid, i, j)

                    elif self.solution_option == 'Highlight correct cells':
                        grid.table.cell(i, j).text = full_grid[i][j]
                        grid.table.cell(i, j).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

                        if sol_grid[i][j] != ' ':
                        # if True:
                            grid.table.cell(i,j).fill.solid()
                            grid.table.cell(i,j).fill.fore_color.rgb = RGBColor(self.colors[2][0], self.colors[2][1], self.colors[2][2])
                            grid.table.cell(i, j).text_frame.paragraphs[0].font.color.rgb = RGBColor(self.colors[1][0],self.colors[1][1],self.colors[1][2])
                            exists, word_obj = self.get_word_length(i, j)
                            values_txt.append(str(i) + '_' + str(j) + word_obj._word)
                            with open("file.txt", "w") as output:
                                output.write(str(values_txt))
                            if exists:
                                self.circle_sol(slide, grid, total_width,word_obj)
                                pass
                            
                        # self.format_cells(grid, i, j)
                    else:
                        grid.table.cell(i, j).text = full_grid[i][j]
                        grid.table.cell(i, j).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

                        if sol_grid[i][j] != ' ':
                            exists, word_obj = self.get_word_length(i, j)

                            if exists:
                                self.circle_sol(slide, grid, total_width,word_obj)
                                pass
                            pass
                        pass
                    pass
                pass
            pass
        pass
        # self.util_id = self.util_id + 1

        #self.all_alphabet[random.randint(0,len(self.all_alphabet)-1)]
    def fill_wordlist(self, grid, rows, columns, wordlist:list,questions=[None],orderAZ=False):
        try:
            if orderAZ:
                wordlist.sort()
                questions.sort()

            index = 0
            #        self.order_option = content_windows['-order_option-']                       # ['Down, then across', 'Across, then down']
            if self.order_option == 'Across, then down':
                #print('A -> D')
                for i in range(rows):
                    for j in range(columns):
                        try:
                            if self.use_questions:
                                grid.table.cell(i, j).text = questions[index]
                                self.format_questions(grid, i, j, questions[index])
                            else:
                                grid.table.cell(i, j).text = wordlist[index]
                                self.format_questions(grid, i, j, wordlist[index])
                        except:
                            pass
                        index += 1
            elif self.order_option == 'Down, then across':
                #print('D -> A')
                for i in range(columns):
                    for j in range(rows):
                        try:
                            if self.use_questions:
                                grid.table.cell(j, i).text = questions[index]
                                self.format_questions(grid, j, i, questions[index])
                            else:
                                grid.table.cell(j, i).text = wordlist[index]
                                self.format_questions(grid, j, i, wordlist[index])
                        except:
                            pass
                        index += 1
            else:
                sys.exit('Only allowed to go either DOWN -> ACROSS or ACROSS -> DOWN.')
        except:
            pass

    def format_questions(self, grid, x, y, word):
        if self.alignment_option == 'left':
            grid.table.cell(x, y).text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
        elif self.alignment_option == 'right':
            grid.table.cell(x, y).text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
        else:
            grid.table.cell(x, y).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

        if self.font_case_option == 'all lower case':
            grid.table.cell(x, y).text = str(word).lower()
        elif self.font_case_option == 'all upper case':
            grid.table.cell(x, y).text = str(word).upper()
        else:
            grid.table.cell(x, y).text = str(word)

        grid.table.cell(x, y).text_frame.paragraphs[0].font.size = Pt(self.words_font_size)

        if self.alignment_option == 'left':
            grid.table.cell(x, y).text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
        elif self.alignment_option == 'right':
            grid.table.cell(x, y).text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
        else:
            grid.table.cell(x, y).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    def format_cells(self,grid,x,y):
        grid.table.cell(x, y).text_frame.paragraphs[0].font.size = Pt(self.font_size)
        grid.table.cell(x, y).text_frame.paragraphs[0].font.bold = self.bold
        grid.table.cell(x, y).text_frame.paragraphs[0].font.italic = self.italic
        grid.table.cell(x, y).text_frame.paragraphs[0].font.name = self.font
        grid.table.cell(x, y).text_frame.paragraphs[0].font.color.rgb = RGBColor(self.colors[0][0],self.colors[0][1],self.colors[0][2])

    def create_slide(self, slide, title, words, wordlist, questions, full_grid, sol_grid,
                     title2=None, words2=None, wordlist2=None, questions2=[None],full_grid2=None, sol_grid2=None, isSol=False):


        if self.show_titles:
            slide.shapes.title.text = str(title)
            slide.shapes.title.text_frame.paragraphs[0].font.size = Pt(self.header_font_size)

        self.center_title(slide)

        if self.d.slide_type in ['1 grid format', '1 grid + hints format']:
            if self.d.slide_type == '1 grid + hints format':
                self.use_questions = True
            self.create_1Grid(slide, title, questions, full_grid, sol_grid, words, isSol)

        elif self.d.slide_type in ['Double squa. format - 2 grid', 'Double rect. format - 2 grid']:
            self.create_Double2Grid(slide, title, words, questions, title2, words2, questions2, full_grid, sol_grid, full_grid2, sol_grid2, isSol)

        elif self.d.slide_type in ['Double squa. format - 1 grid', 'Double rect. format - 1 grid']:
            self.create_Double1Grid(slide, title, words, questions,title2, words2, questions2, full_grid, sol_grid, full_grid2, sol_grid2, isSol)

        self.post_functions()


    def add_slide(self,slide_obj):

        title = None
        wordlist = None
        questions = None
        words = None
        full_grid = None
        sol_grid = None

        title2 = None
        wordlist2 = None
        questions2 = None
        words2 = None
        full_grid2 = None
        sol_grid2 = None

        g = gen(self.rows_count, self.columns_count, self.try_attempts)

        if self.format_display_option not in ['Double rect. format - 2 grid',
                                              'Double squa. format - 2 grid' ]:
            title = slide_obj[0]
            wordlist = slide_obj[1]
            questions = [x.hint_question for x in wordlist]
            words = [x.word for x in wordlist]
            full_grid, sol_grid, tmp = g.make_wordsearch(self.rows_count, self.columns_count, words, allowed_dirs=self.allowed_dirs,allow_backwards_words=True)
            self.word_db.append(tmp)
        else:
            title = slide_obj[0][0]
            wordlist = slide_obj[0][1]
            questions = [x.hint_question for x in wordlist]
            words = [x.word for x in wordlist]
            full_grid, sol_grid, tmp = g.make_wordsearch(self.rows_count, self.columns_count, words, allowed_dirs=self.allowed_dirs, allow_backwards_words=True)
            self.word_db.append(tmp)
            try:
                title2 = slide_obj[1][0]
                wordlist2 = slide_obj[1][1]
                questions2 = [x.hint_question for x in wordlist2]
                words2 = [x.word for x in wordlist2]
                full_grid2, sol_grid2, tmp = g.make_wordsearch(self.rows_count, self.columns_count, words2,allowed_dirs=self.allowed_dirs,
                                                        allow_backwards_words=True)
                self.word_db.append(tmp)
            except:
                pass

        self.sol_database.append(
            Solution(title, questions, words, wordlist, full_grid, sol_grid,
                       title2, questions2, words2, wordlist2, full_grid2, sol_grid2)
        )
        slide = self.presentation.slides.add_slide(self.layout)

        self.create_slide(slide, title, words, wordlist, questions, full_grid, sol_grid,
                          title2, words2, wordlist2, questions2, full_grid2, sol_grid2, False)

    # util_id = 0
    def init_sol(self):
        count = 1
        sys.stdout = self.logger
        for sl in tqdm.tqdm(self.sol_database, desc='> Creating solution slides', unit='solution slide', file=sys.stdout, ascii=False):
            self.util_id = count - 1
            slide = self.presentation.slides.add_slide(self.layout)
            try:
                self.create_slide(slide, sl.title + ' (solution)', sl.words, sl.wordlist, sl.questions, sl.full_grid, sl.sol_grid,
                                  sl.title2 + ' (solution)', sl.words2, sl.wordlist2, sl.questions2, sl.full_grid2, sl.sol_grid2,
                                  sl.isSol)
            except:
                self.create_slide(slide, sl.title + ' (solution)', sl.words, sl.wordlist, sl.questions, sl.full_grid, sl.sol_grid,
                                  sl.title2, sl.words2, sl.wordlist2, sl.questions2, sl.full_grid2, sl.sol_grid2,
                                  sl.isSol
                                  )
            count += 1
        sys.stdout = sys.__stdout__

    def create_Double1Grid(self,slide,title,wordlist,questions,title2,wordlist2,questions2,full_grid,sol_grid,full_grid2,sol_grid2, isSol):
        self.create_Double2Grid(slide,title,wordlist,questions,title2,wordlist2,questions2,full_grid,sol_grid,full_grid2,sol_grid2, isSol)

    def create_Double2Grid(self, slide, title, wordlist,questions, title2, wordlist2,questions2, full_grid, sol_grid, full_grid2, sol_grid2, isSol):
        #max rows x columns = 20x20
        self.get_dimensions(self.format_display_option)
        rows_questions = self.d.rows_questions
        columns_questions = self.d.columns_questions

        grid_words = slide.shapes.add_table(self.rows_count, self.columns_count, Inches(0), Inches(2),
                                            Inches(0), Inches(0))
        tbl_words = grid_words._element.graphic.graphicData.tbl
        tbl_words[0][-1].text = self.style_id
        raw = self.resize_table(self.rows_count, self.columns_count, grid=grid_words)
        total_width_table = raw[0]
        total_height_table = raw[1]
        increase = .35
        while self.WIDTH < total_width_table:
            raw = self.resize_table(self.rows_count, self.columns_count, grid=grid_words,
                                                  increase=increase)
            total_width_table = raw[0]
            total_height_table = raw[1]
            increase += increase
        spacefromRight = self.center_table(grid_words, total_width_table,move_left=2)

        if self.state_wordlist_option != 'On all pages':
            if self.state_wordlist_option == 'No' or (self.state_wordlist_option == 'On solution pages' and isSol==False):
                fromWidth = 4.854625984251949

                if self.display_option == 'In a table':
                    #fromWidth = self.d.width - total_width_table - 1 - spacefromRight
                    grid_questions = slide.shapes.add_table(rows_questions, columns_questions,
                                                            Inches(1), Inches(2),
                                                            Inches(fromWidth-1), Inches(1))
                    tbl_questions = grid_questions._element.graphic.graphicData.tbl
                    tbl_questions[0][-1].text = self.style_id
                    self.fill_wordlist(grid_questions, rows_questions, columns_questions, wordlist, questions=questions,orderAZ=self.sort_words)


                elif self.display_option == 'Seperated by commas':
                    wordlist_sep = [None]
                    if self.use_questions:
                        wordlist_sep = questions
                    else:
                        wordlist_sep = wordlist
                    grid_questions = create_seperated_textfield(slide,1,2,fromWidth - 1,1,'grid_questions',alignment=self.alignment_option,fontsize=self.words_font_size, font_case=self.font_case_option,wordlist=wordlist_sep,orderAZ=self.sort_words)
            else:
                spacefromRight = self.center_table(grid_words, total_width_table)
        else:
            spacefromRight = self.center_table(grid_words, total_width_table)

        if title2 != None:
            fromTop = total_height_table + grid_words.top.inches + 2 # spacing
            fromTop = 12.290748031496102

            grid_words2 = slide.shapes.add_table(self.rows_count, self.columns_count, Inches(0), Inches(fromTop),
                                                Inches(0), Inches(0))
            tbl_words2 = grid_words2._element.graphic.graphicData.tbl
            tbl_words2[0][-1].text = self.style_id
            raw2 = self.resize_table(self.rows_count, self.columns_count, grid=grid_words2)
            total_width_table2 = raw2[0]
            total_height_table2 = raw2[1]
            increase2 = .35
            while self.WIDTH < total_width_table:
                raw2 = self.resize_table(self.rows_count, self.columns_count, grid=grid_words2,
                                        increase=increase2)
                total_width_table2 = raw2[0]
                total_height_table2 = raw2[1]
                increase2 += increase2
            spacefromRight2 = self.center_table(grid_words2, total_width_table2, move_left=2)

            if self.show_titles:
                txBox = slide.shapes.add_textbox(Inches(1), Inches(11.040748031496063), Inches(self.d.width-2), Inches(1))
                #print('txbox top:',txBox.top.inches,fromTop-1.25)

                txBox.name = 'title2'
                tf = txBox.text_frame.paragraphs[0].text = str(title2)
                txBox.text_frame.paragraphs[0].font.size = Pt(self.header_font_size)
                txBox.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
                self.center_title(slide,txBox.name)

            if self.state_wordlist_option != 'On all pages':
                if self.state_wordlist_option == 'No' or (
                        self.state_wordlist_option == 'On solution pages' and isSol == False):
                    #fromWidth = self.d.width - total_width_table2 - 1 - spacefromRight2
                    fromWidth = 4.854625984251949

                    if self.display_option == 'In a table':
                        grid_questions2 = slide.shapes.add_table(rows_questions, columns_questions,
                                                                Inches(1), Inches(fromTop),
                                                                Inches(fromWidth - 1), Inches(1))
                        tbl_questions2 = grid_questions2._element.graphic.graphicData.tbl
                        tbl_questions2[0][-1].text = self.style_id
                        self.fill_wordlist(grid_questions2, rows_questions, columns_questions, wordlist2,questions=questions2,
                                           orderAZ=self.sort_words)


                    elif self.display_option == 'Seperated by commas':
                        wordlist_sep = [None]
                        if self.use_questions:
                            wordlist_sep = questions2
                        else:
                            wordlist_sep = wordlist2
                        grid_questions2 = create_seperated_textfield(slide, 1, fromTop, fromWidth - 1, 1, 'grid_questions2',alignment=self.alignment_option, fontsize=self.words_font_size,font_case=self.font_case_option, wordlist=wordlist_sep,orderAZ=self.sort_words)
                else:
                    spacefromRight2 = self.center_table(grid_words2, total_width_table2)
            else:
                self.center_table(grid_words2, total_width_table2)
            self.fill_grid(grid_words2, self.rows_count, self.columns_count, full_grid2, sol_grid2, isSol)

        self.fill_grid(grid_words, self.rows_count, self.columns_count, full_grid, sol_grid, isSol)



    def create_1Grid(self,slide, title,questions, full_grid, sol_grid, wordlist, isSol):
        grid_words = slide.shapes.add_table(self.rows_count, self.columns_count, Inches(0), Inches(2),
                                            Inches(0), Inches(0))
        tbl_words = grid_words._element.graphic.graphicData.tbl
        tbl_words[0][-1].text = self.style_id

        self.get_dimensions(self.format_display_option)
        total_width_table = self.resize_table(self.rows_count, self.columns_count, grid=grid_words)[0]

        increase = .35
        while self.WIDTH < total_width_table:
            total_width_table = self.resize_table(self.rows_count, self.columns_count, grid=grid_words,
                                                  increase=increase)[0]
            increase += increase

        self.center_table(grid_words, total_width_table)

        if self.state_wordlist_option != 'On all pages':
            if self.state_wordlist_option == 'No' or (self.state_wordlist_option == 'On solution pages' and isSol==False):
                rows_questions = self.d.rows_questions
                columns_questions = self.d.columns_questions
                #print('top:',total_width_table,grid_words.top.inches,.5)
                fromTop = 17
                if total_width_table > 7:
                    #could add dynamic way if font of words are bigger than 20, otherwise could do .5
                    fromTop = total_width_table + grid_words.top.inches + 2

                if self.display_option == 'In a table':
                    grid_questions = slide.shapes.add_table(rows_questions, columns_questions,
                                                            Inches((self.WIDTH - total_width_table) / 2), Inches(fromTop),
                                                            Inches(0), Inches(0))
                    tbl_questions = grid_questions._element.graphic.graphicData.tbl
                    tbl_questions[0][-1].text = self.style_id

                    total_width_table_questions = self.resize_table(rows_questions, columns_questions, grid=grid_questions)[0]
                    self.increase_table(grid_questions, rows_questions, columns_questions, total_width_table_questions, total_width_table)
                    self.fill_wordlist(grid_questions, rows_questions, columns_questions, wordlist,questions=questions,orderAZ=self.sort_words)

                elif self.display_option == 'Seperated by commas':
                    wordlist_sep = [None]
                    if self.use_questions:
                        wordlist_sep = questions
                    else:
                        wordlist_sep = wordlist
                    grid_questions = create_seperated_textfield(slide, (self.WIDTH - total_width_table) / 2, fromTop, 0, 0, 'grid_question', alignment=self.alignment_option,fontsize=self.words_font_size, font_case=self.font_case_option, wordlist=wordlist_sep,orderAZ=self.sort_words)
                    grid_questions_width = self.resize_table(1, 1, grid=grid_questions)[0]
                    self.increase_table(grid_questions, 1, 1, grid_questions_width,
                                        total_width_table)

        self.fill_grid(grid_words,self.rows_count,self.columns_count, full_grid, sol_grid, isSol, total_width=total_width_table, slide=slide)

    def get_word_length(self, i, j):
        _word = None
        exists = False
        
        for word_obj in self.word_db[self.util_id]:
            _loc = word_obj._loc

            if i == _loc[0] and j == _loc[1]:
                exists = True
                _word = word_obj
                break
        return exists, word_obj

    def circle_sol(self, slide, grid, total_width, word_obj):
        _loc_i = word_obj._loc[0]
        _loc_j = word_obj._loc[1]
        _dir = word_obj._dir
        _word = word_obj._word

        cell_size_inches = total_width / self.columns_count  # 1 letter/1 cell
        x_0 = grid.left.inches + (_loc_j * cell_size_inches)
        y_0 = grid.top.inches + (_loc_i * cell_size_inches)
        word_length = cell_size_inches * len(_word)

        shapetest = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x_0), Inches(y_0), Inches(0.2), Inches(0.2))

        shape = None

        if _dir in [(1, 0, 0), (1, 0, 1)]:  # Horizontal
            shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_0), Inches(y_0), Inches(word_length), Inches(cell_size_inches))
        elif _dir in [(0, 1, 0), (0, 1, 1)]:  # Vertical
            shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_0), Inches(y_0), Inches(cell_size_inches), Inches(word_length))
        elif _dir in [(1, 1, 0), (1, 1, 1)]:  # Diagonal (top-left to bottom-right)
            shiftx = int(0.5 * (sqrt(2) - 1) * Inches(word_length))
            shifty = Inches(word_length) / 2 - Inches(word_length) / len(_word) * 0.5
            shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_0) - shiftx, Inches(y_0) + shifty, Inches(word_length*sqrt(2)), Inches(cell_size_inches))
            shape.rotation = 45
        elif _dir in [(1, -1, 0), (1, -1, 1)]:  # Diagonal (bottom-left to top-right)
            shiftx = int(0.5 * (sqrt(2) - 1) * Inches(word_length))
            shifty = Inches(word_length) / 2 - Inches(word_length) / len(_word) * 0.5
            shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_0) - shiftx, Inches(y_0) - shifty, Inches(word_length*sqrt(2)), Inches(cell_size_inches))
            shape.rotation = -45

        else:
            print(f'Direction {_dir} has not been implemented yet!')
            return

        r = random.randint(100,255)
        g = random.randint(100,255)
        b = random.randint(100,255)
        self._make_transparent(shape, r, g, b)

    def _make_transparent(self, shape, r, g, b):
        shape.fill.background()
        shape.line.fill.background()
        line = shape.line
        line.color.rgb = RGBColor(r, g, b)
        line.width = Pt(self.circle_thickness)
        shape.shadow.inherit = False
        effectRef = shape._element.xpath('.//p:style/a:effectRef')[0]
        effectRef.set('idx', '0')


class Default_slide_values:
    def __init__(self,slide_type):
        self.slide_type = slide_type
        self.width = 0
        self.height = 0
        self.rows_questions = 0
        self.columns_questions = 0
        self.isRectangle = False
        self.isTwoGrid = False
        self.isDouble = False

        #print(slide_type)
        if slide_type == '1 grid format':
            self.width = 15
            self.height = 20
            self.rows_questions = 5
            self.columns_questions = 4
            self.isRectangle = False
            self.isTwoGrid = False
            self.isDouble = False

        elif slide_type == '1 grid + hints format':
            self.width = 15
            self.height = 20
            self.rows_questions = 5
            self.columns_questions = 4
            self.isRectangle = False
            self.isTwoGrid = False
            self.isDouble = False

        elif slide_type == 'Double squa. format - 2 grid':
            self.width = 15
            self.height = 22
            self.rows_questions = 20
            self.columns_questions = 1
            self.isRectangle = False
            self.isTwoGrid = True
            self.isDouble = True

        elif slide_type == 'Double rect. format - 2 grid':
            self.width = 15
            self.height = 22
            self.rows_questions = 20
            self.columns_questions = 1
            self.isRectangle = True
            self.isTwoGrid = True
            self.isDouble = True

        elif slide_type == 'Double squa. format - 1 grid':
            self.width = 15
            self.height = 20
            self.rows_questions = 20
            self.columns_questions = 1
            self.isRectangle = False
            self.isTwoGrid = False
            self.isDouble = True

        elif slide_type == 'Double rect. format - 1 grid':
            self.width = 15
            self.height = 20
            self.rows_questions = 20
            self.columns_questions = 1
            self.isRectangle = True
            self.isTwoGrid = False
            self.isDouble = True
