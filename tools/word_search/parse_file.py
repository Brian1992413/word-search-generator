from lib.helpers import *

class Word:
    def __init__(self,word,hint_question):
        self.word = str(word).lower()
        self.hint_question = str(hint_question).lower()


class Parse_File:
    def __init__(self, file, max, window:sg.Window, key_log:str):
        self.file = file
        self.max = max
        self.words = []
        self.titles = []
        self.missing_words = []
        self.finished_slides = []

        self.logger = Logger(window, key_log)


        row_count = 1
        with open(self.file, mode='r', encoding='utf-8-sig') as file_obj:
            reader_obj = csv.reader(file_obj, delimiter='|')
            slide = None
            last_title = ""
            for row_ in reader_obj:
                row = list(filter(None, row_))
                # print(f'row ({len(row)}): {row}')
                if len(row) not in [2, 3, 4]:
                    sys.exit(f'Error occured at the following line ({row_count}): {"|".join(row)}\nPlease fix it before continuing. The formatting it accepts is the following (word|hint_question|slide title if any|missing word if any).\nIf there are more \'|\' it will cause errors.')

                word = row[0].strip()
                hint_question = row[1].strip()

                title = None
                try:
                    title = row[2].strip()
                except:
                    pass

                missing_word = None
                try:
                    missing_word = row[3].strip()
                except:
                    pass

                if title == None:  # if it is NOT a slide
                    self.words.append(Word(word,hint_question))
                else:  # if it is a slide
                    last_title = title
                    self.words.append(Word(word,hint_question))
                    self.titles.append(title)

                if missing_word != None:
                    self.missing_words.append(missing_word)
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
                        self.logger.log(f'adding new node: {prev_title} ({len(pushingP)})')
                        self.finished_slides.append((prev_title, pushingP))
                        pushingP = []
                        self.words = self.words[self.max:]
                except:
                    if (len(self.words) != 0):
                        self.logger.log(f'adding new node: {prev_title} ({len(pushingP)})')
                        self.finished_slides.append((prev_title, self.words))
                        pushingP = []
                        self.words = self.words[self.max:]

        self.titles.clear()
        self.words.clear()

