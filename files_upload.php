<?php

$target_dir = "pdf_library/";

if (!is_dir($target_dir)) {
    
    mkdir($target_dir, 0755, true);

}

$original_filename = basename($_FILES["pdf_file"]["name"]);
$file_extension = strtolower(pathinfo($original_filename, PATHINFO_EXTENSION));

if ($file_extension !== "pdf") {
    die("Error: Only PDF files are allowed.");
}

$unique_filename = uniqid('pdf_', true) . '.' . $file_extension;
$target_file = $target_dir . $unique_filename;

// Step 6: Move the uploaded file from temporary location to the target folder
if (move_uploaded_file($_FILES["pdf_file"]["tmp_name"], $target_file)) {
    echo "File uploaded successfully: " . $unique_filename;
} else {
    echo "Error uploading file.";
}
?>
