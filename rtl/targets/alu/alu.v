// filepath: rtl/targets/alu/alu.v
// -----------------------------------------------------------------------------
// 4-operation ALU (add, sub, and, or). Benign reference design.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module alu #(
    parameter WIDTH = 8
) (
    input  wire [1:0]        op,
    input  wire [WIDTH-1:0]  a,
    input  wire [WIDTH-1:0]  b,
    output reg  [WIDTH-1:0]  result,
    output reg               zero
);

    localparam OP_ADD = 2'd0;
    localparam OP_SUB = 2'd1;
    localparam OP_AND = 2'd2;
    localparam OP_OR  = 2'd3;

    always @(*) begin
        case (op)
            OP_ADD: result = a + b;
            OP_SUB: result = a - b;
            OP_AND: result = a & b;
            OP_OR:  result = a | b;
            default: result = {WIDTH{1'b0}};
        endcase
        zero = (result == {WIDTH{1'b0}});
    end
endmodule
