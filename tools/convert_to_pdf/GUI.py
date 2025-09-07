from lib.helpers import *
import cloudmersive_convert_api_client
from cloudmersive_convert_api_client.rest import ApiException

class WindowGUI:
    def __init__(self, settings={}):
        self.settings = settings
        sg.theme(self.settings['mainTheme'])

        self.font = self.settings['font']
        self.font_normal = self.settings['font_normal']

        self.bpicon_base64 = convert_to_bytes(self.settings['images']['icon'])

        self.width = 800
        self.height = 220

    def launch(self):
        layout = [
            [sg.Push(), sg.Text("PowerPoint File", font=('Arial', 18, 'bold')), sg.Push()],
            [
                sg.Push(),
                sg.Text("Choose the PowerPoint file you wish to convert to PDF"),
                sg.Push(),
            ],
            [
                sg.Push(),
                sg.In(size=(25, 1), enable_events=True, key="-EXPORTFILE-"),
                sg.FileBrowse(initial_folder='tools/convert_to_pdf/',
                              file_types=(("PowerPoint files", "*.pptx"),)),
                sg.Push(),
            ],
            [sg.Push(), sg.Text("Choose where you want to save your PDF file", font=('italic', 12)), sg.Push()],
            [
                sg.Push(),
                sg.In(size=(25, 1), enable_events=True, key="-PDFFILE-"),
                sg.FileSaveAs(file_types=(("PDF files", "*.pdf"),),
                              default_extension="*.pdf", ),
                sg.Push(),
            ],
            [
                sg.Push(),
                sg.Button('Cancel'),
                sg.Button('Ok'),
                sg.Push(),
            ],
        ]
        window = sg.Window("Convert to PDF...",
                                layout=layout,
                                size=(self.width, self.height),
                                resizable=to_bool(self.settings["window_resizable"]),
                                grab_anywhere=to_bool(self.settings["drag_window_anywhere"]),
                                font=self.settings["font_normal"],
                                button_color=self.settings['buttons']['button_color'],
                                auto_size_buttons=True,
                                background_color='#000000',
                                icon=(self.bpicon_base64),
                                finalize=True
                                )
        while True:
            event, values = window.read()

            if event == "Exit" or event == 'Cancel' or event == sg.WIN_CLOSED:
                break

            elif event == 'Ok':
                self.exportfile = values["-EXPORTFILE-"]
                self.pdffile = values["-PDFFILE-"]

                if self.exportfile:
                    if self.pdffile:
                        status = self.convertingtopdf()
                        if status:
                            sg.Popup('Your PowerPoint file has been converted to PDF!')
                        else:
                            sg.Popup('An error occurred while converting the file!')
                        break
                    else:
                        sg.Popup('You need to choose where you want to save your PDF file!')
                else:
                    sg.Popup('You need to choose a the PowerPoint file you wish to convert to PDF!')
        window.close()

    def convertingtopdf(self):
        # Configure API key authorization: Apikey
        configuration = cloudmersive_convert_api_client.Configuration()
        configuration.api_key['Apikey'] = '271a0d41-4bab-479b-8d76-21ec9ecb8954'
        # Uncomment below to setup prefix (e.g. Bearer) for API key, if needed
        # configuration.api_key_prefix['Apikey'] = 'Bearer'

        # create an instance of the API class
        api_instance = cloudmersive_convert_api_client.ConvertDocumentApi(
            cloudmersive_convert_api_client.ApiClient(configuration))
        input_file = self.exportfile  # file | Input file to perform the operation on.

        try:
            # Convert PowerPoint PPTX Presentation to PDF
            api_response = api_instance.convert_document_pptx_to_pdf(input_file)
            with open(self.pdffile, 'wb') as f:
                f.write(api_response.encode())
            return True
        except ApiException as e:
            print(f"Exception when calling ConvertDocumentApi->convert_document_pptx_to_pdf: {e}")
        except Exception as e:
            print(f'An error occured: {e}')
        return False