CREATE DATABASE IF NOT EXISTS quanly_sinhvien;
USE quanly_sinhvien;

CREATE TABLE IF NOT EXISTS sinh_vien (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    ma_sv       VARCHAR(20)  NOT NULL UNIQUE,
    ten_sv      VARCHAR(100) NOT NULL,
    ngay_sinh   DATE,
    gioi_tinh   VARCHAR(10),
    lop         VARCHAR(50),
    sdt         VARCHAR(15),
    dia_chi     TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO sinh_vien (ma_sv, ten_sv, ngay_sinh, gioi_tinh, lop, sdt, dia_chi) VALUES
('SV001', 'Nguyễn Văn An',   '2003-05-10', 'Nam', 'CNTT1', '0901234567', 'Đà Nẵng'),
('SV002', 'Trần Thị Bích',   '2002-08-21', 'Nữ',  'CNTT2', '0912345678', 'Quảng Nam'),
('SV003', 'Lê Văn Cường',    '2003-12-01', 'Nam', 'CNTT1', '0923456789', 'Huế'),
('SV004', 'Phạm Thị Dung',   '2002-03-15', 'Nữ',  'CNTT3', '0934567890', 'Đà Nẵng'),
('SV005', 'Hoàng Văn Em',    '2003-07-30', 'Nam', 'CNTT2', '0945678901', 'Quảng Trị');
