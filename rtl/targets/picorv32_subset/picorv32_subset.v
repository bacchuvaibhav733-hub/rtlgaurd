// filepath: rtl/targets/picorv32_subset/picorv32_subset.v
// -----------------------------------------------------------------------------
// Tiny PicoRV32-style core subset. Educational reference, NOT a complete core.
// Used as a benign golden design for trojan detection experiments.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module picorv32_subset (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        mem_valid,
    output reg         mem_ready,
    input  wire [31:0] mem_rdata,
    input  wire        mem_wready,
    output reg  [31:0] mem_addr,
    output reg  [31:0] mem_wdata,
    output reg         mem_wen,
    output reg  [3:0]  mem_wstrb,
    output reg         trap
);

    localparam [2:0] S_RESET   = 3'd0;
    localparam [2:0] S_FETCH   = 3'd1;
    localparam [2:0] S_DECODE  = 3'd2;
    localparam [2:0] S_EXECUTE = 3'd3;
    localparam [2:0] S_TRAP    = 3'd4;

    reg  [2:0]  state_reg;
    reg  [31:0] pc;
    reg  [31:0] instr_reg;
    reg  [31:0] regs [0:15];
    reg  [31:0] next_pc;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_reg <= S_RESET;
            pc        <= 32'h0000_0000;
            mem_addr  <= 32'd0;
            mem_wen   <= 1'b0;
            mem_ready <= 1'b0;
            trap      <= 1'b0;
        end else begin
            case (state_reg)
                S_RESET: begin
                    pc        <= 32'h0000_0000;
                    mem_ready <= 1'b0;
                    trap      <= 1'b0;
                    state_reg <= S_FETCH;
                end
                S_FETCH: begin
                    mem_addr  <= pc;
                    mem_ready <= 1'b0;
                    if (mem_valid) begin
                        instr_reg <= mem_rdata;
                        state_reg <= S_DECODE;
                    end
                end
                S_DECODE: begin
                    case (instr_reg[6:0])
                        7'b0000011: state_reg <= S_EXECUTE; // load
                        7'b0100011: state_reg <= S_EXECUTE; // store
                        7'b0110011: state_reg <= S_EXECUTE; // alu
                        default:    state_reg <= S_TRAP;
                    endcase
                end
                S_EXECUTE: begin
                    pc        <= next_pc;
                    mem_ready <= 1'b1;
                    mem_wen   <= 1'b0;
                    state_reg <= S_FETCH;
                end
                S_TRAP: begin
                    trap <= 1'b1;
                end
                default: state_reg <= S_RESET;
            endcase
        end
    end

    always @(*) begin
        next_pc = pc + 32'd4;
    end
endmodule
