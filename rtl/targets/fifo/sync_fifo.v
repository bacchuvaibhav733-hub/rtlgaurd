// filepath: rtl/targets/fifo/sync_fifo.v
// -----------------------------------------------------------------------------
// Parameterized synchronous FIFO. Benign reference design.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module sync_fifo #(
    parameter integer WIDTH = 8,
    parameter integer DEPTH = 16
) (
    input  wire             clk,
    input  wire             rst_n,
    input  wire             wr_en,
    input  wire [WIDTH-1:0] wr_data,
    input  wire             rd_en,
    output reg  [WIDTH-1:0] rd_data,
    output reg              full,
    output reg              empty,
    output reg  [$clog2(DEPTH):0] count
);

    localparam ADDR_W = $clog2(DEPTH);

    reg [WIDTH-1:0] mem [0:DEPTH-1];
    reg [ADDR_W:0]  wr_ptr;
    reg [ADDR_W:0]  rd_ptr;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            wr_ptr <= 0;
            rd_ptr <= 0;
            count  <= 0;
            full   <= 1'b0;
            empty  <= 1'b1;
        end else begin
            full  <= (wr_ptr[ADDR_W] != rd_ptr[ADDR_W]) && (wr_ptr[ADDR_W-1:0] == rd_ptr[ADDR_W-1:0]);
            empty <= (wr_ptr == rd_ptr);

            case ({wr_en && !full, rd_en && !empty})
                2'b10: begin
                    mem[wr_ptr[ADDR_W-1:0]] <= wr_data;
                    wr_ptr <= wr_ptr + 1;
                end
                2'b01: begin
                    rd_data <= mem[rd_ptr[ADDR_W-1:0]];
                    rd_ptr  <= rd_ptr + 1;
                end
                2'b11: begin
                    mem[wr_ptr[ADDR_W-1:0]] <= wr_data;
                    rd_data <= mem[rd_ptr[ADDR_W-1:0]];
                    wr_ptr  <= wr_ptr + 1;
                    rd_ptr  <= rd_ptr + 1;
                end
                default: ;
            endcase

            case ({wr_en && !full, rd_en && !empty})
                2'b10: count <= count + 1;
                2'b01: count <= count - 1;
                default: ;
            endcase
        end
    end
endmodule
