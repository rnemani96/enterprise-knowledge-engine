from pathlib import Path
import logging
logger = logging.getLogger(__name__)

class DocumentValidator:

    ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv"}
    MAX_FILE_SIZE = 10 * 1024 * 1024

    def validate_extension(self, file_path):
        logger.info("Document extension validation started")
        ext = (Path(file_path).suffix).lower()

        if ext in self.ALLOWED_EXTENSIONS:
            logger.info(f"Document extension validation completed")
            return True

        else:

            logger.warning(f"{ext} File extension not allowed")
            raise ValueError(f"{ext} File extension not allowed")




    def validate_file_size(self, file_path):
        logger.info("Document file size validation started")

        try:
            file_size = Path(file_path).stat().st_size
            if file_size > self.MAX_FILE_SIZE :
                raise ValueError(f"The file_size should be less than {self.MAX_FILE_SIZE}")
            else:
                return True
        except:
            raise FileNotFoundError("The file path does not exist")



    def validate_file_exists(self,filepath):
        logger.info("Document file exist validation started")

        if Path(filepath).is_file():
            logger.info(f"Document file exist validation completed")
            return True
        else:
            raise FileNotFoundError("The file path does not exist")

