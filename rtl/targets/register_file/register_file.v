// filepath: rtl/targets/register_file/register_file.v
// -----------------------------------------------------------------------------
// 16 x 32-bit register file with synchronous read/write. Benign reference.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module register_file #(
    parameter ADDR_W = 4,
    parameter DATA_W = 32
) (
    input  wire                  clk,
    input  wire                  we,
    input  wire [ADDR_W-1:0]     waddr,
    input  wire [ADDR_W-1:0]     raddr,
    input  wire [DATA_W-1:0]     wdata,
    output reg  [DATA_W-1:0]     rdata
);

    reg [DATA_W-1:0] regs [0:(1 << ADDR_W) - 1];

    always @(posedge clk) begin
        if (we) regs[waddr] <= wdata;
    end

    always @(*) rdata = regs[raddr];
endmodule
